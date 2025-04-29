import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
from loguru import logger
from typing import Tuple, List, Dict, Any

import plotly
import plotly.graph_objects as go
import plotly.io as pio
import plotly.express as px

from prophet import Prophet
from sklearn.metrics import mean_squared_error

# Balance Forecast Graph
def balance_forecast_graph(df: pd.DataFrame) -> str:
    """
    Generate a balance forecast visualization using Plotly based on the given DataFrame.

    Parameters:
    df (pd.DataFrame): DataFrame containing at least a 'date' column and a 'balance' column.

    Returns:
    str: A JSON string representation of the Plotly figure containing the balance forecast.

    Raises:
    ValueError: If the number of transactions is fewer than 5 or the duration is less than 2 months.

    Notes:
    The function fits a Prophet model with hyperparameter tuning to the historical balance data,
    and then generates a forecast plot showing historical balances, forecasted balances, and
    confidence intervals. The optimal parameters are selected based on validation data.
    """
    logger.info("Starting balance forecast")
    if len(df) < 5:
        logger.warning("Number of transactions are too few. Forecasting not performed.")
        return {"error": "Number of transactions are too few. Forecasting not performed."}

    try:
        # Check duration
        def check_duration(df: pd.DataFrame) -> Tuple[bool, pd.Timedelta]:
            duration = pd.to_datetime(df["date"].max()) - pd.to_datetime(df["date"].min())
            return duration >= pd.Timedelta("60 days"), duration

        valid_duration, duration = check_duration(df)
        if not valid_duration:
            logger.warning("Duration is less than 2 months. Forecasting not performed.")
            return {"error": "Duration is less than 2 months. Forecasting not performed."}

        # Splitting data into training and validation
        training_data = df.iloc[: -int(len(df) * 0.2)]
        validation_data = df.iloc[-int(len(df) * 0.2) :]

        # Hyperparameter search space
        hyperparameters: Dict[str, List[Any]] = {
            "changepoint_prior_scale": [0.01, 0.05, 0.1],
            "interval_width": [0.90, 0.95],
            "weekly_fourier_order": [3, 5],
            "monthly_fourier_order": [3, 5],
            "forecast_period": [30, duration.days // 6],
        }

        def forecast_data(
            forecast_df: pd.DataFrame,
            forecast_period: int,
            changepoint_prior_scale: float,
            interval_width: float,
            weekly_fourier_order: int,
            monthly_fourier_order: int,
        ) -> Tuple[Prophet, pd.DataFrame]:
            model = Prophet(
                changepoint_prior_scale=changepoint_prior_scale,
                interval_width=interval_width,
            )
            model.add_seasonality(name="weekly", period=7, fourier_order=weekly_fourier_order)
            model.add_seasonality(name="monthly", period=30.5, fourier_order=monthly_fourier_order)
            model.fit(forecast_df)
            future = model.make_future_dataframe(periods=forecast_period)
            return model, model.predict(future)

        # Grid search over hyperparameters
        best_score = float("inf")
        best_params = None
        for fp in hyperparameters["forecast_period"]:
            for cps in hyperparameters["changepoint_prior_scale"]:
                for iw in hyperparameters["interval_width"]:
                    for wfo in hyperparameters["weekly_fourier_order"]:
                        for mfo in hyperparameters["monthly_fourier_order"]:
                            model, _ = forecast_data(
                                training_data[["date", "balance"]].rename(columns={"date": "ds", "balance": "y"}),
                                fp, cps, iw, wfo, mfo,
                            )
                            validation_prediction = model.predict(
                                validation_data[["date"]].rename(columns={"date": "ds"})
                            )
                            score = np.sqrt(mean_squared_error(validation_data["balance"], validation_prediction["yhat"]))
                            if score < best_score:
                                best_score = score
                                best_params = (cps, iw, wfo, mfo, fp)

        # Re-fit model with best hyperparameters on full data
        cps, iw, wfo, mfo, fp = best_params
        forecast_df = df[["date", "balance"]].rename(columns={"date": "ds", "balance": "y"})
        model, forecast = forecast_data(forecast_df, fp, cps, iw, wfo, mfo)

        # Plotly visualization
        initial_forecast_date = forecast["ds"].iloc[-fp]
        final_forecast_date = forecast["ds"].iloc[-1]
        initial_forecast_balance = forecast["yhat"].iloc[-fp]
        final_forecast_balance = forecast["yhat"].iloc[-1]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat"], mode="lines", name="Forecasted Balance",
                                 line=dict(color="#98ADF5")))
        fig.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat_upper"], fill=None, mode="lines",
                                 line=dict(color="#7590F0"), showlegend=False))
        fig.add_trace(go.Scatter(x=forecast["ds"], y=forecast["yhat_lower"], fill="tonexty", mode="lines",
                                 line=dict(color="#7590F0"), name="Confidence Interval"))

        # Modify historical balance trace to show only dots (no line)
        fig.add_trace(go.Scatter(
            x=df["date"],
            y=df["balance"],
            mode="markers",  # Display only markers
            name="Historical Balance",
            marker=dict(color="black", size=6)  # Adjust marker color and size as needed
        ))

        # Add vertical lines for "Forecast Start" and "Forecast End" using add_shape
        fig.add_shape(
            type="line",
            x0=initial_forecast_date,
            y0=forecast["yhat_lower"].min(),  # Start from the bottom of the plot
            x1=initial_forecast_date,
            y1=forecast["yhat_upper"].max(),  # Go to the top of the plot
            line=dict(color="#41C293", dash="dash"),
        )
        fig.add_shape(
            type="line",
            x0=final_forecast_date,
            y0=forecast["yhat_lower"].min(),
            x1=final_forecast_date,
            y1=forecast["yhat_upper"].max(),
            line=dict(color="#F66868", dash="dash"),
        )

        # Add annotations for "Forecast Start" and "Forecast End"
        fig.add_annotation(
            x=initial_forecast_date,
            y=forecast["yhat_upper"].max(),
            text="Forecast Start",
            showarrow=True,
            arrowhead=1,
            ax=0,
            ay=-40,  # Adjust vertical positioning of the annotation
            font=dict(color="#41C293")
        )

        fig.add_annotation(
            x=final_forecast_date,
            y=forecast["yhat_upper"].max(),
            text="Forecast End",
            showarrow=True,
            arrowhead=1,
            ax=0,
            ay=-40,
            font=dict(color="#F66868")
        )

        # Update layout to format x-axis ticks and enhance legend
        fig.update_layout(
            height = 450,
            width = 1172,
            autosize = False,
            title="Balance Forecast Over Time",
            title_font=dict(size=20, color="black", family="Albert Sans"),
            title_x=0.5,
            xaxis_title="Date",
            xaxis_title_font=dict(family="Albert Sans", size=16, color="black"),
            yaxis_title="Balance",
            yaxis_title_font=dict(family="Albert Sans", size=16, color="black"),
            xaxis=dict(
                tickformat="%Y-%m-%d",  # Set x-axis date format
                tickangle=0
            ),
            
            legend=dict(
                # x=1, y=1, traceorder="normal",
                # itemsizing="constant",
                # title_text="Legend",
                # font=dict(size=16, family="Albert Sans")  # Enhanced legend font size and family
                orientation="h",  # Horizontal orientation for the legend
                x=0,  # Align to the left
                y=-0.2,  # Place below the graph (adjust as needed)
                xanchor="left",
                yanchor="top",
                traceorder="normal",
                itemsizing="constant",
                title_text="Legend",
                font=dict(size=16, family="Albert Sans")),
            margin=dict(l=50, r=50, t=50, b=50),
            template="plotly_white"
        )

        # Add legend entries for initial and final forecast balances
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(color="#41C293", symbol="square"),
            showlegend=True,
            name=f"Initial Forecasted Balance: {initial_forecast_balance:.2f}"
        ))
        fig.add_trace(go.Scatter(
            x=[None], y=[None], mode="markers",
            marker=dict(color="#F66868", symbol="square"),
            showlegend=True,
            name=f"Final Forecasted Balance: {final_forecast_balance:.2f}"
        ))

        # Convert plot to JSON format
        forecast_json = pio.to_json(fig)
        logger.info("Balance forecast graphs completed successfully")
        return forecast_json

    except Exception as e:
        logger.error(f"An error occurred in balance_forecast_graph: {str(e)}")
        return {"error": f"An error occurred: {str(e)}"}

# Balance Trends Graph
def balance_trends_graph(df):
    """
    Plot various types of balance trends and statistics based on the given DataFrame.

    Parameters:
    df (DataFrame): The DataFrame containing balance-related columns like 'g_month_plus_year', 'balance', and 'excel_amt'.

    Returns:
    dict: A dictionary containing Plotly JSON representations of various balance trend plots.
    """
    try:
        # Prepare data
        first_df = df.groupby("g_month_plus_year").first()
        opening_bal = first_df.balance - first_df.excel_amt
        closing_bal = df.groupby("g_month_plus_year").last().balance
        highest_bal = df.groupby("g_month_plus_year")["balance"].max()
        lowest_bal = df.groupby("g_month_plus_year")["balance"].min()
        avg_bal = df.groupby("g_month_plus_year").mean().balance

        # Create a DataFrame for visualization
        temp_df = pd.DataFrame({
            "Opening Balance": opening_bal,
            "Closing Balance": closing_bal,
            "Highest Balance": highest_bal,
            "Lowest Balance": lowest_bal,
            "Average Balance": avg_bal
        }).reset_index().rename(columns={"g_month_plus_year": "Month"})

        # Format the 'Month' column to display as 'Jan 2020', 'Feb 2020', etc.
        temp_df['Month'] = pd.to_datetime(temp_df['Month']).dt.strftime('%b %Y')

        # Prepare to return Plotly JSON
        plots_json = {}

        # Bar Graph: Opening and Closing Balances
        fig_bar = go.Figure()

        # Opening Balance bar
        fig_bar.add_trace(go.Bar(
            x=temp_df['Month'],
            y=temp_df['Opening Balance'],
            name='Opening Balance',
            marker_color='#98ADF5',
            textposition='none'  # Remove values inside the bars
        ))

        # Closing Balance bar
        fig_bar.add_trace(go.Bar(
            x=temp_df['Month'],
            y=temp_df['Closing Balance'],
            name='Closing Balance',
            marker_color='#7590F0',
            textposition='none'
        ))

        # Update layout for the bar chart
        fig_bar.update_layout(
            title=dict(
                text="Opening and Closing Balances Over Months",
                x=0.5,  # Centers the title
                font=dict(size=12)  # Change title font size to 20px
                 ),
            xaxis=dict(
                title="Month, Year",
                titlefont=dict(size=10),
                tickfont=dict(size=10)  # Set x-axis title font size
                ),
            yaxis=dict(
                title="Balance",
                titlefont=dict(size=10),
                tickfont=dict(size=10)
                ),
            xaxis_title="Month, Year",
            yaxis_title="Balance",
            barmode='group',
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Albert Sans", size=14, color="black"),
            height = 210, #350
            width = 420, #700
            legend=dict(
                font=dict(size=8),
                x=0.5,  # Move legend slightly to the right
                y=-0.3,  # Align legend to the top
                xanchor='center',
                yanchor='top',
                orientation = 'h'
            ),
            margin=dict(l=5, r=5, t=30, b=50)
        )

        plots_json['bar_graph'] = json.dumps(fig_bar, cls=plotly.utils.PlotlyJSONEncoder)

        # Monthly Average Balance Plot
        avg_balance_df = df.groupby(['g_month_plus_year'], sort=False).mean()['balance'].reset_index()
        avg_balance_df['g_month_plus_year'] = pd.to_datetime(avg_balance_df['g_month_plus_year']).dt.strftime('%b %Y')

        fig_mab = px.bar(
            avg_balance_df,
            x='g_month_plus_year',
            y='balance',
            title='Monthly Average Balance',
            color_discrete_sequence=['#7590F0']
        )

        fig_mab.update_traces(
            textposition='none'  # Remove values inside the bars
        )

        fig_mab.update_layout(
            title=dict(
                text="Monthly Average Balance",
                x=0.5,  # Centers the title
                font=dict(size=12)  # Change title font size to 20px
                 ),
            xaxis=dict(
                title="Month, Year",
                titlefont=dict(size=10),
                tickfont=dict(size=10)  # Set x-axis title font size
                ),
            yaxis=dict(
                title="Balance",
                titlefont=dict(size=10),
                tickfont=dict(size=10)
                ),
            xaxis_title="Month, Year",
            yaxis_title="Balance",
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Albert Sans", size=14, color="black"),
            height = 210,
            width = 420,
            legend=dict(
                font=dict(size=8),
                x=0.5,  # Move legend slightly to the right
                y=-0.2,  # Align legend to the top
                xanchor='center',
                yanchor='top',
                orientation = 'h'
            ),
            margin=dict(l=5, r=5, t=30, b=5)
        )

        plots_json['monthly_avg_balance'] = json.dumps(fig_mab, cls=plotly.utils.PlotlyJSONEncoder)

        # Violin Plot: Distribution of all balances
        fig_violin = go.Figure()

        fig_violin.add_trace(go.Violin(
            y=temp_df['Opening Balance'],
            name='Opening Balance',
            line_color='#41C293',
            box_visible=True,
            meanline_visible=True
        ))

        fig_violin.add_trace(go.Violin(
            y=temp_df['Closing Balance'],
            name='Closing Balance',
            line_color='#F66868',
            box_visible=True,
            meanline_visible=True
        ))

        fig_violin.add_trace(go.Violin(
            y=temp_df['Highest Balance'],
            name='Highest Balance',
            line_color='#FFB347',
            box_visible=True,
            meanline_visible=True
        ))

        fig_violin.add_trace(go.Violin(
            y=temp_df['Lowest Balance'],
            name='Lowest Balance',
            line_color='#7590F0',
            box_visible=True,
            meanline_visible=True
        ))

        fig_violin.add_trace(go.Violin(
            y=temp_df['Average Balance'],
            name='Average Balance',
            line_color='#FFD45D ',
            box_visible=True,
            meanline_visible=True
        ))

        fig_violin.update_layout(
            title=dict(
            text="Violin Plot of Balance Distributions",
            x=0.5,  # Centers the title
            font=dict(size=12)  # Change title font size to 20px
                ),
            xaxis=dict(
                title="Month, Year",
                titlefont=dict(size=10),
                tickfont=dict(size=10)  # Set x-axis title font size
                ),
            yaxis=dict(
                title="Balance",
                titlefont=dict(size=10),
                tickfont=dict(size=10)
                ),
            title_x=0.5,
            yaxis_title="Balance",
            plot_bgcolor='white',
            paper_bgcolor='white',
            font=dict(family="Albert Sans", size=10, color="black"),
            height = 210,
            width = 420,
            margin=dict(l=5, r=5, t=30, b=5),
            showlegend=False

        )

        plots_json['violin_plot'] = json.dumps(fig_violin, cls=plotly.utils.PlotlyJSONEncoder)

        logger.info("Balance trends graphs completed successfully")
        return plots_json

    except Exception as e:
        logger.error(f"An error occurred while plotting balance_trends_graph: {e}")
        return {}




def transaction_summary_graph(df):
    """
    Generate Plotly visualizations related to monthly debit and credit transactions and return as prettified JSON.

    Parameters:
    -----------
    df : DataFrame
        Input data frame containing transaction details. Should contain columns 'g_month_plus_year', 'debit', and 'credit'.

    Returns:
    --------
    dict
        Dictionary containing prettified JSON representations of the saved graphs.
    """
    try:
        # Grouping and aggregating the data
        df['date'] = pd.to_datetime(df['date'])
        df['month_year'] = df['date'].dt.to_period('M')
        
        monthly_summary = df.groupby('month_year').agg({
            'debit': 'sum',
            'credit': 'sum'
        }).reset_index()
        
        monthly_summary['formatted_month_year'] = monthly_summary['month_year'].dt.strftime('%b %Y')
        monthly_summary['formatted_debit'] = monthly_summary['debit'].apply(lambda x: f'{x:.0f}')
        monthly_summary['formatted_credit'] = monthly_summary['credit'].apply(lambda x: f'{x:.0f}')
        
        # Create the traces with thinner bars for the bar chart (for debit and credit amounts)
        trace_debit = go.Bar(
            x=monthly_summary['formatted_month_year'],
            y=monthly_summary['debit'],
            name='Debit',
            marker=dict(color='#7590F0'),
            width=0.4  # Set bar width to make it thinner
        )

        trace_credit = go.Bar(
            x=monthly_summary['formatted_month_year'],
            y=monthly_summary['credit'],
            name='Credit',
            marker=dict(color='#98ADF5'),
            width=0.4  # Set bar width to make it thinner
        )

        # Create the layout for the plot
        layout = go.Layout(
            title='Comparison of Monthly Debit and Credit Transactions',
            title_font=dict(size=12, color="black", family="Albert Sans"),
            title_x=0.5,
            xaxis=dict(
                title='Month, Year',
                title_font=dict(family="Albert Sans", size=10, color="black"),
                tickangle=0,
                showgrid=False,
                tickmode='array',
                tickvals=monthly_summary['formatted_month_year'],
                ticktext=monthly_summary['formatted_month_year'],
                tickfont=dict(size=10, color="black",family="Albert Sans")
            ),
            yaxis=dict(
                title='Amount',
                title_font=dict(family="Albert Sans", size=10, color="black"),
                showgrid=True,
                zeroline=True,
                autorange=True, # Enable automatic range adjustment
                tickfont=dict(size=10, color="black",family="Albert Sans")
            ),
            barmode='group',
            # legend=dict(
            #     title=dict(text="Transaction Type"),
            #     font=dict(family="Albert Sans", size=8, color="black")
            # ),
            legend=dict(
                font=dict(family="Albert Sans", size=8, color="black"),
                #font=dict(family="Albert Sans", size=8, color="black"),
                x=0.5,  # Move legend slightly to the right
                y=-0.3,  # Align legend to the top
                xanchor='center',
                yanchor='top',
                orientation = 'h'
            ),
            showlegend=True,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=5, r=5, t=30, b=5,pad=1),  # Adjust margins for responsiveness
            height=210,
            width=420,  # Reduced width to 600
        )

        # Create the figure and return the plotly JSON with auto responsiveness
        fig = go.Figure(data=[trace_debit, trace_credit], layout=layout)
        json_bar = fig.to_json()

        # Pie Chart for Credit/Debit Ratio
        sum_df = df.groupby("g_month_plus_year").sum()
        total_debit = sum_df['debit'].sum()
        total_credit = sum_df['credit'].sum()

        # Create the pie chart
        fig_pie = go.Figure(data=[go.Pie(
            labels=["Debit", "Credit"],
            values=[total_debit, total_credit],
            hole=0.8,  # Increased hole size to make it look better
            marker=dict(colors=['#F66868', '#41C293']),
            textinfo='none',  # Show only percentage in the chart
            hoverinfo='label+value+percent',  # Show label, value, and percent on hover
        )])

        # Update layout to include title, annotations, and adjust size
        fig_pie.update_layout(
            title="Credit to Debit Ratio",
            title_font=dict(size=12, color="black", family="Albert Sans"),
            title_x=0.5,
            legend=dict(
                yanchor="bottom",
                y=-0.3,
                xanchor="center",
                x=0.5,
                orientation='h',
                font=dict(family="Albert Sans", size=8, color="black")
            ),
            annotations=[
                dict(
                    text=f"Total Debit: {total_debit:.2f}<br>Total Credit: {total_credit:.2f}",
                    x=1, y=-0.1,
                    xref="paper", yref="paper",
                    showarrow=False,
                    font=dict(size=10, color="black", family="Albert Sans") 
                )
            ],
            height=210,
            width=280,  # Reduced width to 600
            margin=dict(l=5, r=5, t=30, b=5),  # Adjust margins for responsiveness
        )

        # Convert figures to JSON with auto-responsiveness
        json_pie = json.dumps(fig_pie, cls=plotly.utils.PlotlyJSONEncoder)

        # Count the debit and credit transactions (not the values, but the number of non-NaN transactions)
        monthly_counts = df.groupby('month_year').agg(
            debit_count=('debit', 'count'),  # Count of non-NaN debit transactions
            credit_count=('credit', 'count')  # Count of non-NaN credit transactions
        ).reset_index()

        monthly_counts['formatted_month_year'] = monthly_counts['month_year'].dt.strftime('%b %Y')
        monthly_counts['formatted_debit_count'] = monthly_counts['debit_count'].apply(lambda x: f'{x}')
        monthly_counts['formatted_credit_count'] = monthly_counts['credit_count'].apply(lambda x: f'{x}')

        # Create traces for debit and credit counts in the stacked bar chart
        trace_debit_count = go.Bar(
            x=monthly_counts['formatted_month_year'],
            y=monthly_counts['debit_count'],
            name='Debit Count',
            marker=dict(color='#98ADF5'),
            width=0.4  # Set bar width to make it thinner
        )

        trace_credit_count = go.Bar(
            x=monthly_counts['formatted_month_year'],
            y=monthly_counts['credit_count'],
            name='Credit Count',
            marker=dict(color='#7590F0'),
            width=0.4  # Set bar width to make it thinner
        )

        # Layout for stacked bar chart of transaction counts
        layout_count = go.Layout(
            title='Count of Transactions',
            title_font=dict(size=12, color="black", family="Albert Sans"),
            title_x=0.5,
            xaxis=dict(
                title='Month, Year',
                title_font=dict(family="Albert Sans", size=10, color="black"),
                tickangle=0,
                showgrid=False,
                tickmode='array',
                tickvals=monthly_counts['formatted_month_year'],
                ticktext=monthly_counts['formatted_month_year'],
                tickfont=dict(size=10,color="black",family="Albert Sans")
            ),
            yaxis=dict(
                title='Transaction Count',
                title_font=dict(family="Albert Sans", size=10, color="black"),
                showgrid=True,
                zeroline=True,
                autorange=True,  # Enable automatic range adjustment
                tickfont=dict(size=10, color="black",family="Albert Sans")
            ),
            barmode='stack',  # Stacked bar chart
            legend=dict(
                #title=dict(text="Transaction Type"),
                font=dict(family="Albert Sans", size=8, color="black"),
                yanchor = "bottom",
                y = -0.5,
                xanchor = "center",
                x = 0.5,
                orientation = "h"
            ),
            showlegend=True,
            plot_bgcolor='white',
            paper_bgcolor='white',
            margin=dict(l=5, r=5, t=30, b=5,pad=1),  # Adjust margins for responsiveness
            bargap=0.1,  # Reduce gap between bars
            bargroupgap=0.1,  # Reduce gap between grouped bars
            height=210,
            width=420,  # Reduced width to 600
        )

        # Create the figure and return the plotly JSON for transaction counts with auto-responsiveness
        fig_count = go.Figure(data=[trace_debit_count, trace_credit_count], layout=layout_count)
        json_count = fig_count.to_json()

        # Return all three JSON graphs
        logger.info("Transaction summary graphs completed successfully")
        return {
            "stacked_bar": json_bar, 
            "pie_chart": json_pie,
            "transaction_counts": json_count  # Add the new count graph
        }
    except Exception as e:
        logger.error(f"Error generating transaction_summary_graph: {str(e)}")
        return {}
    
    
