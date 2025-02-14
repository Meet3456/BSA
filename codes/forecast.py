import random
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import os
import logging
from typing import Tuple, List, Dict, Any

from matplotlib.patches import FancyArrowPatch
from pandas.api.types import CategoricalDtype
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error

# Set up logging

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def balance_forecast(df: pd.DataFrame, file_name: str = "forecast_balance") -> str:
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
        fig, ax = plt.subplots(figsize=(15, 8))
        model.plot(forecast, ax=ax)

        # Generate a random color for the forecasted balance line

        forecasted_balance_color = "#" + "%06x" % random.randint(0, 0xFFFFFF)

        # Change the color of the forecasted balance to a random color and bold

        ax.get_lines()[1].set_color(forecasted_balance_color)
        ax.get_lines()[1].set_linewidth(2)

        ax.set_title(
            "Balance Forecast Over Time\n (Predicting Future Balance Based on Historical Data)",
            fontsize=18,
        )
        ax.set_xlabel("Date", fontsize=14)
        ax.set_ylabel("Balance", fontsize=14)
        ax.grid(color="grey", linestyle="-", linewidth=0.25, alpha=0.5)

        # Fill the confidence interval

        ax.fill_between(
            forecast["ds"],
            forecast["yhat_lower"],
            forecast["yhat_upper"],
            color="skyblue",
            alpha=0.3,
        )

        # Add vertical lines for initial and final forecast dates

        initial_forecast_date = forecast["ds"].iloc[-forecast_period]
        final_forecast_date = forecast["ds"].iloc[-1]
        ax.axvline(x=initial_forecast_date, color="red", linestyle="--", lw=2)
        ax.axvline(x=final_forecast_date, color="green", linestyle="--", lw=2)

        # Annotate the initial and final forecasted balances

        initial_forecast_balance = forecast["yhat"].iloc[-forecast_period]
        final_forecast_balance = forecast["yhat"].iloc[-1]
        ax.annotate(
            "Forecast Start",
            xy=(initial_forecast_date, initial_forecast_balance),
            xytext=(
                initial_forecast_date,
                initial_forecast_balance + forecast["yhat"].std(),
            ),
            arrowprops=dict(arrowstyle="->", color="red"),
            fontsize=10,
            color="red",
        )
        ax.annotate(
            "Forecast End",
            xy=(final_forecast_date, final_forecast_balance),
            xytext=(
                final_forecast_date,
                final_forecast_balance + 2 * forecast["yhat"].std(),
            ),
            arrowprops=dict(arrowstyle="->", color="green"),
            fontsize=10,
            color="green",
        )

        # Legend

        legend_labels = [
            "Historical Balance",
            "Forecasted Balance",
            "95% Confidence Interval",
            f"Forecast Start (next {forecast_period} days)",
            f"Initial Forecasted Balance: {initial_forecast_balance:.2f}",
            f"Final Forecasted Balance: {final_forecast_balance:.2f}",
        ]
        ax.legend(legend_labels, loc="upper right", fontsize=10)

        plt.tight_layout()

        # Save the plot images inside the 'graph_images' folder

        svg_image_path = os.path.join("graph_images", f"{file_name}.svg")
        png_image_path = os.path.join("graph_images", f"{file_name}.png")

        plt.savefig(svg_image_path, format="svg")
        plt.savefig(png_image_path, format="png")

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

        def save_plot_advanced(
            model: Prophet,
            forecast: pd.DataFrame,
            forecast_period: int,
            file_name: str,
            axes: List[plt.Axes],
        ) -> str:
            logger.info("Generating advanced forecast plots")
            sns.set_style("whitegrid")
            initial_forecast_date = forecast["ds"].iloc[-forecast_period]
            final_forecast_date = forecast["ds"].iloc[-1]
            random_colors = [
                "#" + "%06x" % random.randint(0, 0xFFFFFF) for _ in range(6)
            ]
            axes[0].plot(
                forecast["ds"], forecast["yhat"], color="purple", lw=2, label="Forecast"
            )
            axes[0].fill_between(
                forecast["ds"],
                forecast["yhat_lower"],
                forecast["yhat_upper"],
                color="purple",
                alpha=0.3,
                label="95% Confidence Interval",
            )
            axes[0].plot(
                df["date"],
                df["balance"],
                color="darkblue",
                lw=2,
                label="Original values",
            )
            axes[0].set_title("Forecasted vs Original Balance", fontsize=18)
            axes[0].legend()
            axes[0].axvspan(
                df["date"].min(),
                initial_forecast_date,
                facecolor="lightgrey",
                alpha=0.5,
            )
            axes[0].axvspan(
                initial_forecast_date,
                final_forecast_date,
                facecolor="lightyellow",
                alpha=0.5,
            )

            axes[0].text(
                x=forecast["ds"].iloc[len(forecast) // 2],
                y=forecast["yhat"].max() * 1.1,
                s="Purple line shows predicted future balance; the closer it is to the dark blue line, the better.",
                fontsize=10,
                color="black",
                ha="center",
            )

            rolling_mean = df["balance"].rolling(window=7, min_periods=1).mean()
            rolling_std = df["balance"].rolling(window=7, min_periods=1).std()

            axes[1].plot(
                df["date"],
                rolling_mean,
                color=random_colors[5],
                lw=2,
                label="Rolling Mean",
            )
            axes[1].fill_between(
                df["date"],
                rolling_mean - rolling_std,
                rolling_mean + rolling_std,
                color=random_colors[5],
                alpha=0.2,
                label="Rolling Std Dev",
            )

            axes[1].set_title(
                "Rolling Mean and Std Dev\n (Average balance over the past week for each day)",
                fontsize=18,
            )
            axes[1].set_ylabel("Balance", fontsize=14)
            axes[1].legend(loc="upper left")
            axes[1].grid(color="grey", linestyle="-", linewidth=0.25, alpha=0.5)

            df["month_name"] = pd.to_datetime(df["date"]).dt.strftime("%B %Y")

            # Create a sorted list of unique month_names

            sorted_months = sorted(
                df["month_name"].unique(),
                key=lambda x: pd.to_datetime(x, errors="coerce"),
            )

            # Create an ordered category type with sorted_months

            month_order = CategoricalDtype(categories=sorted_months, ordered=True)

            # Cast the 'month_name' column to the new ordered categorical type

            df["month_name"] = df["month_name"].astype(month_order)

            sns.boxplot(
                x="month_name",
                y="balance",
                data=df,
                ax=axes[2],
                palette=sns.color_palette("pastel"),
            )
            sns.swarmplot(
                x="month_name", y="balance", data=df, ax=axes[2], color=".25"
            )  # Swarm plot
            means = df.groupby("month_name")["balance"].mean()
            means.plot(ax=axes[2], color="red", marker="o", label="Mean")

            axes[2].set_title(
                "Box Plot of Balance by Month\n(Shows distribution of balances each month)",
                fontsize=18,
            )

            axes[2].set_ylabel("Balance", fontsize=14)
            axes[2].set_xlabel("Month", fontsize=14)

            axes[2].legend(loc="upper right")

            axes[2].grid(
                color="grey",
                linestyle="-",
                linewidth=0.25,
                alpha=0.5,
                label="Grid\n(Helps in reading values accurately)",
            )

            model_components = ["trend", "weekly", "monthly"]
            component_titles = [
                "Trend Component of Balance Over Time \n(Shows the general direction of balance over time) ",
                "Weekly Seasonality: Regular Patterns During a Week \n (Shows the typical fluctuation within a week)",
                "Monthly Seasonality: Regular Patterns During a Month \n (Shows the typical fluctuation within a month)",
            ]

            for i, component in enumerate(model_components):
                axes[3 + i].plot(
                    forecast["ds"],
                    forecast[component],
                    color=random_colors[i + 2],
                    lw=2,
                )

                axes[3 + i].set_title(component_titles[i], fontsize=18)
                axes[3 + i].set_ylabel(component.capitalize(), fontsize=14)
                axes[3 + i].grid(color="grey", linestyle="-", linewidth=0.25, alpha=0.5)
                axes[3 + i].axvline(
                    x=initial_forecast_date, color="red", linestyle="--", lw=2
                )
                axes[3 + i].axvline(
                    x=final_forecast_date, color="green", linestyle="--", lw=2
                )
                axes[3 + i].add_patch(
                    FancyArrowPatch(
                        (initial_forecast_date, 0),
                        (initial_forecast_date, 0.2),
                        arrowstyle="-|>",
                        mutation_scale=15,
                        color="red",
                    )
                )
                axes[3 + i].add_patch(
                    FancyArrowPatch(
                        (final_forecast_date, 0),
                        (final_forecast_date, 0.2),
                        arrowstyle="-|>",
                        mutation_scale=15,
                        color="green",
                    )
                )
            axes[3].set_xlabel("Date", fontsize=14)
            plt.tight_layout()

            svg_image_path = os.path.join("graph_images", f"{file_name}.svg")
            png_image_path = os.path.join("graph_images", f"{file_name}.png")

            plt.savefig(svg_image_path, format="svg")
            plt.savefig(png_image_path, format="png")

            logger.info(
                f"Advanced forecast plots saved as {file_name}.svg and {file_name}.png"
            )
            return f"Advanced trend and seasonality forecasting completed and charts saved as {file_name}.svg and {file_name}.png"

        valid_duration, duration = check_duration(df)
        if not valid_duration:
            logger.warning("Duration is less than 2 months. Forecasting not performed.")
            return "Duration is less than 2 months. Forecasting not performed."
        forecast_period = duration.days // 3
        forecast_df = df[["date", "balance"]]
        forecast_df.columns = ["ds", "y"]

        logger.info(f"Forecasting for {forecast_period} days")
        model, forecast = forecast_data(forecast_df, forecast_period)

        sns.set_style("whitegrid")
        fig, axes = plt.subplots(6, 1, figsize=(15, 25))

        result_message = save_plot_advanced(
            model, forecast, forecast_period, file_name, axes
        )

        return result_message
    except Exception as e:
        logger.error(
            f"An error occurred in balance_trend_seasonality_forecast: {str(e)}"
        )
        return f"An error occurred: {str(e)}"


def forecast_main(df: pd.DataFrame) -> str:
    logger.info("Starting main forecasting function")
    try:
        # Check if 'graph_images' folder exists, create if not

        if not os.path.exists("graph_images"):
            os.mkdir("graph_images")
            logger.info("Created 'graph_images' folder")
        # Call the functions and log their return messages

        balance_forecast_message = balance_forecast(df)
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
