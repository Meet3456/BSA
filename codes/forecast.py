import random
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import os
from prophet.plot import plot_plotly
import logging
from typing import Tuple, List, Dict, Any
from plotly.subplots import make_subplots
import plotly.graph_objects as go
from matplotlib.patches import FancyArrowPatch
from pandas.api.types import CategoricalDtype
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error

# Set up logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def balance_forecast(df: pd.DataFrame, req_id, file_name: str = "forecast_balance") -> str:
    logger.info("Starting balance forecast")
    if len(df) < 5:
        logger.warning("Number of transactions are too few. Forecasting not performed.")
        return "Number of transactions are too few. Forecasting not performed."
    try:

        def check_duration(df: pd.DataFrame) -> Tuple[bool, pd.Timedelta]:
            duration = pd.to_datetime(df["date"].max()) - pd.to_datetime(
                df["date"].min()
            )
            return duration >= pd.Timedelta("60 days"), duration

        valid_duration, duration = check_duration(df)
        if not valid_duration:
            logger.warning("Duration is less than 2 months. Forecasting not performed.")
            return "Duration is less than 2 months. Forecasting not performed."
        logger.info(f"Data duration: {duration.days} days")

        # Splitting data into training and validation

        training_data = df.iloc[: -int(len(df) * 0.2)]
        validation_data = df.iloc[-int(len(df) * 0.2) :]

        # Hyperparameter search space

        hyperparameters: Dict[str, List[Any]] = {
            "changepoint_prior_scale": [0.01, 0.05, 0.1],
            "interval_width": [0.90, 0.95],
            "weekly_fourier_order": [3, 5],
            "monthly_fourier_order": [3, 5],
            "forecast_period": [
                30,
                duration.days // 6,
            ],
        }

        # def forecast_data(
        #     forecast_df: pd.DataFrame,
        #     forecast_period: int,
        #     changepoint_prior_scale: float,
        #     interval_width: float,
        #     weekly_fourier_order: int,
        #     monthly_fourier_order: int,
        # ) -> Tuple[Prophet, pd.DataFrame]:
        #     model = Prophet(
        #         changepoint_prior_scale=changepoint_prior_scale,
        #         interval_width=interval_width,
        #     )
        #     model.add_seasonality(
        #         name="weekly", period=7, fourier_order=weekly_fourier_order
        #     )
        #     model.add_seasonality(
        #         name="monthly", period=30.5, fourier_order=monthly_fourier_order
        #     )
        #     model.fit(forecast_df)
        #     future = model.make_future_dataframe(periods=forecast_period)
        #     return model, model.predict(future)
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
            model.add_seasonality(
                name="weekly", period=7, fourier_order=weekly_fourier_order
            )
            model.add_seasonality(
                name="monthly", period=30.5, fourier_order=monthly_fourier_order
            )
            model.fit(forecast_df)
            future = model.make_future_dataframe(periods=forecast_period)
            return model, model.predict(future)

        # Grid search over hyperparameters

        best_score = float("inf")
        best_params = None

        logger.info("Starting hyperparameter grid search")
        for fp in hyperparameters["forecast_period"]:
            for cps in hyperparameters["changepoint_prior_scale"]:
                for iw in hyperparameters["interval_width"]:
                    for wfo in hyperparameters["weekly_fourier_order"]:
                        for mfo in hyperparameters["monthly_fourier_order"]:
                            model, _ = forecast_data(
                                training_data[["date", "balance"]].rename(
                                    columns={"date": "ds", "balance": "y"}
                                ),
                                fp,
                                cps,
                                iw,
                                wfo,
                                mfo,
                            )
                            validation_prediction = model.predict(
                                validation_data[["date"]].rename(columns={"date": "ds"})
                            )
                            score = np.sqrt(
                                mean_squared_error(
                                    validation_data["balance"],
                                    validation_prediction["yhat"],
                                )
                            )  # RMSE
                            if score < best_score:
                                best_score = score
                                best_params = (cps, iw, wfo, mfo, fp)
        logger.info("Hyperparameter grid search completed")

        # Re-fitting with best hyperparameters on complete data

        cps, iw, wfo, mfo, fp = best_params
        forecast_period = fp  # use the best value for the forecast period
        forecast_df = df[["date", "balance"]]
        forecast_df.columns = ["ds", "y"]
        model, forecast = forecast_data(forecast_df, forecast_period, cps, iw, wfo, mfo)

        # Calculate MAPE for the best hyperparameters

        validation_prediction = model.predict(
            validation_data[["date"]].rename(columns={"date": "ds"})
        )
        mape = mean_absolute_percentage_error(
            validation_data["balance"],
            validation_prediction["yhat"],
        )

        logger.info("Generating forecast plot")
        sns.set_style("whitegrid")
        # fig, ax = plt.subplots(figsize=(15, 8))
        # model.plot(forecast, ax=ax)
        fig= plot_plotly(model, forecast)

        # # Generate a random color for the forecasted balance line

        forecasted_balance_color = "#" + "%06x" % random.randint(0, 0xFFFFFF)

        # # Change the color of the forecasted balance to a random color and bold
        # ax.get_lines()[1].set_color(forecasted_balance_color)
        # ax.get_lines()[1].set_linewidth(2)
        fig.update_traces(
            selector=dict(name="yhat"),
            line=dict(color=forecasted_balance_color, width=2)
        )

        # ax.set_title(
        #     "Balance Forecast Over Time\n (Predicting Future Balance Based on Historical Data)",
        #     fontsize=18,
        # )
        # ax.set_xlabel("Date", fontsize=14)
        # ax.set_ylabel("Balance", fontsize=14)
        # ax.grid(color="grey", linestyle="-", linewidth=0.25, alpha=0.5)

        fig.update_layout(
            title= "Balance Forecast Over Time\n(Predicting Future Balance Based on Historical Data)",
            xaxis_title= "Date",
            yaxis_title= "Balance",
            width= 1000,
            height= 600
        )

        # Add vertical lines for initial and final forecast dates

        initial_forecast_date = forecast["ds"].iloc[-forecast_period]
        final_forecast_date = forecast["ds"].iloc[-1]
        fig.add_vline(x=initial_forecast_date, line=dict(color="red", dash="dash", width=2))
        fig.add_vline(x=final_forecast_date, line=dict(color="green", dash="dash", width=2))

        # Annotate the initial and final forecasted balances
        initial_forecast_balance = forecast["yhat"].iloc[-forecast_period]
        final_forecast_balance = forecast["yhat"].iloc[-1]
        fig.add_annotation(
            x=initial_forecast_date,
            y=initial_forecast_balance,
            text="Forecast Start",
            showarrow=True,
            arrowhead=2,
            ax=0,
            ay=-40,
            arrowcolor="red",
            font=dict(color="red", size=10)
        )

        fig.add_annotation(
            x=final_forecast_date,
            y=final_forecast_balance,
            text="Forecast End",
            showarrow=True,
            arrowhead=2,
            ax=0,
            ay=-40,
            arrowcolor="green",
            font=dict(color="green", size=10)
        )
        # ax.annotate(
        #     "Forecast End",
        #     xy=(final_forecast_date, final_forecast_balance),
        #     xytext=(
        #         final_forecast_date,
        #         final_forecast_balance + 2 * forecast["yhat"].std(),
        #     ),
        #     arrowprops=dict(arrowstyle="->", color="green"),
        #     fontsize=10,
        #     color="green",
        # )

        # Legend

        legend_labels = [
            "Historical Balance",
            "Forecasted Balance",
            "95% Confidence Interval",
            f"Forecast Start (next {forecast_period} days)",
            f"Initial Forecasted Balance: {initial_forecast_balance:.2f}",
            f"Final Forecasted Balance: {final_forecast_balance:.2f}",
        ]
        # ax.legend(legend_labels, loc="upper right", fontsize=10)
        fig.update_layout(showlegend=True)
        fig.update_layout(legend_title_text="Legend")
        fig.for_each_trace(lambda trace: trace.update(name=legend_labels.pop(0)))

        # plt.tight_layout()

        # Save the plot images inside the 'graph_images' folder

        svg_image_path = os.path.join(f"graph_images_{req_id}", f"{file_name}.svg")
        png_image_path = os.path.join(f"graph_images_{req_id}", f"{file_name}.png")

        # fig.savefig(svg_image_path, format="svg")
        # plt.savefig(png_image_path, format="png")
        fig.write_image(svg_image_path)
        fig.write_image(png_image_path)


        logger.info(
            f"Best Hyperparameters: Forecast Period: {fp} days, Changepoint Prior Scale: {cps}, Interval Width: {iw}, Weekly Fourier Order: {wfo}, Monthly Fourier Order: {mfo}"
        )
        logger.info(f"Best RMSE: {best_score:.2f}")
        logger.info(f"MAPE for best hyperparameters: {mape:.2f}")

        return f"Forecasting completed and chart saved as {file_name}.svg and {file_name}.png"
    except Exception as e:
        logger.error(f"An error occurred in balance_forecast: {str(e)}")
        return f"An error occurred: {str(e)}"


def balance_trend_seasonality_forecast(
    df: pd.DataFrame, file_name: str = "forecast_balance_trend_seasonality"
) -> str:
    logger.info("Starting balance trend and seasonality forecast")
    try:
        if len(df) < 5:
            logger.warning(
                "Number of transactions are too few. Forecasting not performed."
            )
            return "Number of transactions are too few. Forecasting not performed."

        def check_duration(df: pd.DataFrame) -> Tuple[bool, pd.Timedelta]:
            duration = pd.to_datetime(df["date"].max()) - pd.to_datetime(
                df["date"].min()
            )
            return duration >= pd.Timedelta("60 days"), duration

        def forecast_data(
            forecast_df: pd.DataFrame, forecast_period: int
        ) -> Tuple[Prophet, pd.DataFrame]:
            model = Prophet(interval_width=0.95, weekly_seasonality=True)
            model.add_seasonality(name="monthly", period=30.5, fourier_order=5)
            model.fit(forecast_df)
            future = model.make_future_dataframe(periods=forecast_period)
            return model, model.predict(future)
        
    except:
        logger.error(f"An error occurred in balance_trend_seasonality_forecast: {str(e)}")
        return f"An error occurred: {str(e)}"

def save_plot_advanced(model: Prophet, forecast: pd.DataFrame, forecast_period: int, file_name: str, axes: List) -> str:
    try:
        logger.info("Generating advanced forecast plots with Plotly")

        def hex_to_rgba(hex_color, alpha):
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f"rgba({r},{g},{b},{alpha})"

        random_colors = ["#" + "%06x" % random.randint(0, 0xFFFFFF) for _ in range(6)]

        initial_forecast_date = forecast["ds"].iloc[-forecast_period]
        final_forecast_date = forecast["ds"].iloc[-1]

        subplot_titles = [
            "Forecasted vs Original Balance",
            "Rolling Mean and Std Dev\n(Average balance over the past week for each day)",
            "Box Plot of Balance by Month\n(Shows distribution of balances each month)",
            "Trend Component of Balance Over Time\n(Shows the general direction of balance over time)",
            "Weekly Seasonality: Regular Patterns During a Week\n(Shows the typical fluctuation within a week)",
            "Monthly Seasonality: Regular Patterns During a Month\n(Shows the typical fluctuation within a month)"
        ]
        fig = make_subplots(rows=6, cols=1, subplot_titles=subplot_titles, vertical_spacing=0.1)
        fig.add_trace(
            go.Scatter(
                x=forecast["ds"],
                y=forecast["yhat"],
                mode="lines",
                name="Forecast",
                line=dict(color="purple", width=2)
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=forecast["ds"],
                y=forecast["yhat_upper"],
                mode="lines",
                line=dict(color="purple", width=0),
                showlegend=False,
                hoverinfo="skip"
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=forecast["ds"],
                y=forecast["yhat_lower"],
                mode="lines",
                fill="tonexty",
                fillcolor="rgba(128,0,128,0.3)",
                line=dict(color="purple", width=0),
                name="95% Confidence Interval",
                hoverinfo="skip"
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df["balance"],
                mode="lines",
                name="Original values",
                line=dict(color="darkblue", width=2)
            ),
            row=1, col=1
        )
        fig.add_shape(
            type="rect",
            xref="x1", yref="paper",
            x0=df["date"].min(), x1=initial_forecast_date,
            y0=0, y1=1,
            fillcolor="lightgrey",
            opacity=0.5,
            layer="below",
            line_width=0
        )
        fig.add_shape(
            type="rect",
            xref="x1", yref="paper",
            x0=initial_forecast_date, x1=final_forecast_date,
            y0=0, y1=1,
            fillcolor="lightyellow",
            opacity=0.5,
            layer="below",
            line_width=0
        )
        mid_date = forecast["ds"].iloc[len(forecast) // 2]
        max_yhat = forecast["yhat"].max()
        fig.add_annotation(
            x=mid_date,
            y=max_yhat * 1.1,
            xref="x1", yref="y1",
            text="Purple line shows predicted future balance; the closer it is to the dark blue line, the better.",
            showarrow=False,
            font=dict(size=10, color="black")
        )

        rolling_mean = df["balance"].rolling(window=7, min_periods=1).mean()
        rolling_std = df["balance"].rolling(window=7, min_periods=1).std()
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=rolling_mean,
                mode="lines",
                name="Rolling Mean",
                line=dict(color=random_colors[5], width=2)
            ),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=rolling_mean + rolling_std,
                mode="lines",
                line=dict(color=random_colors[5], width=0),
                showlegend=False,
                hoverinfo="skip"
            ),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=rolling_mean - rolling_std,
                mode="lines",
                fill="tonexty",
                fillcolor=hex_to_rgba(random_colors[5], 0.2),
                line=dict(color=random_colors[5], width=0),
                name="Rolling Std Dev",
                hoverinfo="skip"
            ),
            row=2, col=1
        )

        df["month_name"] = pd.to_datetime(df["date"]).dt.strftime("%B %Y")
        sorted_months = sorted(df["month_name"].unique(), key=lambda x: pd.to_datetime(x, errors="coerce"))
        fig.add_trace(
            go.Box(
                x=df["month_name"],
                y=df["balance"],
                name="Balance Distribution",
                boxpoints="all",
                jitter=0.3,
                marker=dict(color="lightpink"),
                showlegend=False
            ),
            row=3, col=1
        )
        means = df.groupby("month_name")["balance"].mean().reindex(sorted_months)
        fig.add_trace(
            go.Scatter(
                x=sorted_months,
                y=means.values,
                mode="lines+markers",
                name="Mean",
                line=dict(color="red")
            ),
            row=3, col=1
        )
        fig.update_xaxes(categoryorder="array", categoryarray=sorted_months, row=3, col=1)

        model_components = ["trend", "weekly", "monthly"]
        component_titles = [
            "Trend Component of Balance Over Time\n(Shows the general direction of balance over time)",
            "Weekly Seasonality: Regular Patterns During a Week\n(Shows the typical fluctuation within a week)",
            "Monthly Seasonality: Regular Patterns During a Month\n(Shows the typical fluctuation within a month)"
        ]
        for i, component in enumerate(model_components):
            row_idx = 4 + i
            fig.add_trace(
                go.Scatter(
                    x=forecast["ds"],
                    y=forecast[component],
                    mode="lines",
                    name=component.capitalize(),
                    line=dict(color=random_colors[i+2], width=2)
                ),
                row=row_idx, col=1
            )
            fig.add_vline(
                x=initial_forecast_date,
                line=dict(color="red", dash="dash", width=2),
                row=row_idx, col=1
            )
            fig.add_vline(
                x=final_forecast_date,
                line=dict(color="green", dash="dash", width=2),
                row=row_idx, col=1
            )
            fig.add_annotation(
                x=initial_forecast_date,
                y=0.05,
                xref=f"x{row_idx}",
                yref="paper",
                showarrow=True,
                arrowhead=2,
                arrowsize=1,
                arrowcolor="red",
                ax=0,
                ay=-30
            )
            fig.add_annotation(
                x=final_forecast_date,
                y=0.05,
                xref=f"x{row_idx}",
                yref="paper",
                showarrow=True,
                arrowhead=2,
                arrowsize=1,
                arrowcolor="green",
                ax=0,
                ay=-30
            )
            fig.update_yaxes(title_text=component.capitalize(), row=row_idx, col=1)
            if row_idx == 4:
                fig.update_xaxes(title_text="Date", row=row_idx, col=1)

        fig.update_layout(height=1500, width=900, showlegend=True, template="plotly_white")

        svg_image_path = os.path.join("graph_images", f"{file_name}.svg")
        png_image_path = os.path.join("graph_images", f"{file_name}.png")
        fig.write_image(svg_image_path, format="svg")
        fig.write_image(png_image_path, format="png")

        logger.info(f"Advanced forecast plots saved as {file_name}.svg and {file_name}.png")
        return f"Advanced trend and seasonality forecasting completed and charts saved as {file_name}.svg and {file_name}.png"

    except Exception as e:
        logger.error(f"An error occurred in save_plot_advanced: {str(e)}")
        return f"An error occurred: {str(e)}"
    
    
def forecast_main(df: pd.DataFrame, req_id) -> str:
    logger.info("Starting main forecasting function")
    try:
        # Check if 'graph_images' folder exists, create if not

        if not os.path.exists(f"graph_images_{req_id}"):
            os.mkdir(f"graph_images_{req_id}")
            logger.info("Created 'graph_images' folder")
        # Call the functions and log their return messages

        balance_forecast_message = balance_forecast(df, req_id)
        logger.info(balance_forecast_message)

        balance_trend_seasonality_forecast_message = balance_trend_seasonality_forecast(
            df
        )
        logger.info(balance_trend_seasonality_forecast_message)

        logger.info("All forecast plots saved successfully.")
        return "All forecast plots saved successfully."
    except Exception as e:
        logger.error(f"An error occurred in main function: {str(e)}")
        return f"An error occurred in main function: {str(e)}"
