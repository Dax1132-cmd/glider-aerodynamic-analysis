
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


class WingAnalysis:
    """
    Processes and compares AG35 and SD7037 finite-wing
    aerodynamic data exported from XFLR5.

    The analysis compares:
    - Maximum sampled lift-to-drag ratio
    - Lift and drag characteristics
    - Drag components
    - Drag at identical lift coefficients

    Results are numerical predictions from XFLR5,
    not experimental flight measurements.
    """

    def __init__(self, data_directory="data/xflr5"):

        self.data_directory = Path(data_directory)

        self.results_directory = Path("results/plots")
        self.processed_directory = Path("data/processed")

        self.results_directory.mkdir(parents=True, exist_ok=True)
        self.processed_directory.mkdir(parents=True, exist_ok=True)

        self.datasets = {}

        self.speeds = [4.0, 4.6, 4.8]

        self.file_map = {
            "AG35_4.0": "AG35/agT1-4.0 m_s-LLT.txt",
            "AG35_4.6": "AG35/agT1-4.6 m_s-LLT.txt",
            "AG35_4.8": "AG35/agT1-4.8 m_s-LLT.txt",

            "SD7037_4.0": "SD7037/sdT1-4.0 m_s-LLT.txt",
            "SD7037_4.6": "SD7037/sdT1-4.6 m_s-LLT.txt",
            "SD7037_4.8": "SD7037/sdT1-4.8 m_s-LLT.txt"
        }

    # --------------------------------------------------
    # 1. LOAD INDIVIDUAL XFLR5 DATASET
    # --------------------------------------------------

    def load_file(self, file_path):

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"XFLR5 data file not found: {file_path}"
            )

        data = pd.read_csv(
            file_path,
            sep=r"\s+",
            skiprows=6
        )

        required_columns = [
            "alpha", "CL", "CDi", "CDv", "CD", "Cm"
        ]

        missing = [
            column for column in required_columns
            if column not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing columns in {file_path}: {missing}"
            )

        data = data[required_columns].copy()

        data = data.apply(pd.to_numeric, errors="coerce")

        if data.empty:
            raise ValueError(f"Empty dataset: {file_path}")

        if not np.isfinite(data.to_numpy()).all():
            raise ValueError(
                f"Non-finite values found in {file_path}"
            )

        if (data["CD"] <= 0).any():
            raise ValueError(
                f"Non-positive drag coefficient in {file_path}"
            )

        if (data["CL"] <= 0).any():
            raise ValueError(
                f"Non-positive lift coefficient in {file_path}"
            )

        data["L_D"] = data["CL"] / data["CD"]

        return data

    # --------------------------------------------------
    # 2. LOAD ALL SIX DATASETS
    # --------------------------------------------------

    def load_all_datasets(self):

        self.datasets.clear()

        for name, relative_path in self.file_map.items():

            full_path = self.data_directory / relative_path

            self.datasets[name] = self.load_file(full_path)

            print(
                f"Loaded {name}: "
                f"{len(self.datasets[name])} data points"
            )

        print(
            f"\nSuccessfully loaded "
            f"{len(self.datasets)} XFLR5 datasets."
        )

    # --------------------------------------------------
    # 3. MAXIMUM SAMPLED L/D ANALYSIS
    # --------------------------------------------------

    def calculate_performance(self):

        if not self.datasets:
            raise RuntimeError(
                "Load XFLR5 datasets before calculating performance."
            )

        results = []

        for name, data in self.datasets.items():

            best_index = data["L_D"].idxmax()

            best_point = data.loc[best_index]

            results.append({

                "Dataset": name,

                "Alpha_deg": best_point["alpha"],

                "CL": best_point["CL"],

                "CD": best_point["CD"],

                "CDi": best_point["CDi"],

                "CDv": best_point["CDv"],

                "Maximum_L_D": best_point["L_D"]

            })

        return pd.DataFrame(results)

    # --------------------------------------------------
    # 4. COMMON CL RANGE
    # --------------------------------------------------

    def get_common_cl_range(self, speed):

        ag = self.datasets[f"AG35_{speed}"]
        sd = self.datasets[f"SD7037_{speed}"]

        lower = max(
            ag["CL"].min(),
            sd["CL"].min()
        )

        upper = min(
            ag["CL"].max(),
            sd["CL"].max()
        )

        if upper <= lower:
            raise ValueError(
                f"No common CL range at {speed} m/s."
            )

        return lower, upper

    # --------------------------------------------------
    # 5. INTERPOLATION AT IDENTICAL CL
    # --------------------------------------------------

    @staticmethod
    def interpolate_at_cl(data, cl_values):

        sorted_data = (
            data.sort_values("CL")
            .drop_duplicates(subset="CL", keep="first")
        )

        if len(sorted_data) < 2:
            raise ValueError(
                "At least two unique CL values are required."
            )

        cl_min = sorted_data["CL"].min()
        cl_max = sorted_data["CL"].max()

        if np.any(cl_values < cl_min) or np.any(cl_values > cl_max):
            raise ValueError(
                "Interpolation requested outside available CL range."
            )

        result = {}

        columns = ["CD", "CDi", "CDv", "alpha", "Cm"]

        for column in columns:

            result[column] = np.interp(
                cl_values,
                sorted_data["CL"].to_numpy(),
                sorted_data[column].to_numpy()
            )

        return pd.DataFrame(
            result,
            index=cl_values
        )

    # --------------------------------------------------
    # 6. DRAG COMPARISON AT IDENTICAL CL
    # --------------------------------------------------

    def compare_at_identical_cl(self):

        if not self.datasets:
            raise RuntimeError(
                "Load XFLR5 datasets first."
            )

        all_results = []

        target_cl_values = np.array([
            0.2, 0.3, 0.4, 0.5,
            0.6, 0.7, 0.8, 0.9
        ])

        for speed in self.speeds:

            ag = self.datasets[f"AG35_{speed}"]
            sd = self.datasets[f"SD7037_{speed}"]

            lower, upper = self.get_common_cl_range(speed)

            cl_values = target_cl_values[
                (target_cl_values >= max(lower, 0.0))
                & (target_cl_values <= upper)
            ]

            if len(cl_values) < 2:
                raise ValueError(
                    f"Insufficient common CL range at {speed} m/s."
                )

            ag_interp = self.interpolate_at_cl(ag, cl_values)
            sd_interp = self.interpolate_at_cl(sd, cl_values)

            for cl in cl_values:

                ag_cd = ag_interp.loc[cl, "CD"]
                sd_cd = sd_interp.loc[cl, "CD"]

                ag_cdi = ag_interp.loc[cl, "CDi"]
                sd_cdi = sd_interp.loc[cl, "CDi"]

                ag_cdv = ag_interp.loc[cl, "CDv"]
                sd_cdv = sd_interp.loc[cl, "CDv"]

                # Positive value means AG35 has lower CD.
                drag_advantage = (
                    (sd_cd - ag_cd) / sd_cd
                ) * 100

                all_results.append({

                    "Speed_m_s": speed,

                    "CL": cl,

                    "AG35_CD": ag_cd,
                    "SD7037_CD": sd_cd,

                    "AG35_CDi": ag_cdi,
                    "SD7037_CDi": sd_cdi,

                    "AG35_CDv": ag_cdv,
                    "SD7037_CDv": sd_cdv,

                    "AG35_L_D": cl / ag_cd,
                    "SD7037_L_D": cl / sd_cd,

                    "AG35_drag_advantage_percent":
                        drag_advantage

                })

        return pd.DataFrame(all_results)

    # --------------------------------------------------
    # 7. PLOT CL VS ALPHA
    # --------------------------------------------------

    def plot_cl_vs_alpha(self):

        plt.figure(figsize=(10, 6))

        for name, data in self.datasets.items():

            plt.plot(
                data["alpha"],
                data["CL"],
                label=name
            )

        plt.xlabel("Angle of Attack (degrees)")
        plt.ylabel("Lift Coefficient (CL)")
        plt.title("Finite-Wing Lift Characteristics")

        plt.grid(True)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            self.results_directory / "CL_vs_alpha.png",
            dpi=300
        )

        plt.close()

    # --------------------------------------------------
    # 8. PLOT CD VS CL
    # --------------------------------------------------

    def plot_cd_vs_cl(self):

        plt.figure(figsize=(10, 6))

        for name, data in self.datasets.items():

            sorted_data = data.sort_values("CL")

            plt.plot(
                sorted_data["CL"],
                sorted_data["CD"],
                label=name
            )

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Drag Coefficient (CD)")
        plt.title("Finite-Wing Drag Polar")

        plt.grid(True)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            self.results_directory / "CD_vs_CL.png",
            dpi=300
        )

        plt.close()

    # --------------------------------------------------
    # 9. PLOT L/D VS CL
    # --------------------------------------------------

    def plot_ld_vs_cl(self):

        plt.figure(figsize=(10, 6))

        for name, data in self.datasets.items():

            sorted_data = data.sort_values("CL")

            plt.plot(
                sorted_data["CL"],
                sorted_data["L_D"],
                label=name
            )

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("Lift-to-Drag Ratio")
        plt.title("Finite-Wing Aerodynamic Efficiency")

        plt.grid(True)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            self.results_directory / "LD_vs_CL.png",
            dpi=300
        )

        plt.close()

    # --------------------------------------------------
    # 10. PLOT DRAG AT IDENTICAL CL
    # --------------------------------------------------

    def plot_identical_cl_drag(self, comparison):

        for speed in self.speeds:

            subset = comparison[
                comparison["Speed_m_s"] == speed
            ]

            plt.figure(figsize=(9, 6))

            plt.plot(
                subset["CL"],
                subset["AG35_CD"],
                marker="o",
                label="AG35"
            )

            plt.plot(
                subset["CL"],
                subset["SD7037_CD"],
                marker="s",
                label="SD7037"
            )

            plt.xlabel("Lift Coefficient (CL)")
            plt.ylabel("Total Drag Coefficient (CD)")

            plt.title(
                f"Drag Comparison at Identical CL - {speed} m/s"
            )

            plt.grid(True)
            plt.legend()
            plt.tight_layout()

            plt.savefig(
                self.results_directory
                / f"Identical_CL_Drag_{speed:.1f}ms.png",
                dpi=300
            )

            plt.close()

    # --------------------------------------------------
    # 11. PLOT AG35 DRAG ADVANTAGE
    # --------------------------------------------------

    def plot_drag_advantage(self, comparison):

        plt.figure(figsize=(10, 6))

        for speed in self.speeds:

            subset = comparison[
                comparison["Speed_m_s"] == speed
            ]

            plt.plot(
                subset["CL"],
                subset["AG35_drag_advantage_percent"],
                marker="o",
                label=f"{speed} m/s"
            )

        plt.axhline(0, linestyle="--")

        plt.xlabel("Lift Coefficient (CL)")
        plt.ylabel("AG35 Drag Advantage (%)")

        plt.title(
            "Percentage Drag Advantage of AG35 over SD7037"
        )

        plt.grid(True)
        plt.legend()
        plt.tight_layout()

        plt.savefig(
            self.results_directory / "AG35_Drag_Advantage.png",
            dpi=300
        )

        plt.close()

    # --------------------------------------------------
    # 12. SAVE NUMERICAL RESULTS
    # --------------------------------------------------

    def save_results(self, performance, comparison):

        performance.to_csv(
            self.processed_directory
            / "Finite_Wing_Maximum_Performance.csv",
            index=False
        )

        comparison.to_csv(
            self.processed_directory
            / "Identical_CL_Comparison.csv",
            index=False
        )

        print("\nNumerical XFLR5 results saved successfully.")

    # --------------------------------------------------
    # 13. GENERATE ALL COMPARISON PLOTS
    # --------------------------------------------------

    def generate_comparison_plots(self, comparison):

        self.plot_cl_vs_alpha()
        self.plot_cd_vs_cl()
        self.plot_ld_vs_cl()
        self.plot_identical_cl_drag(comparison)
        self.plot_drag_advantage(comparison)

        print("\nAll finite-wing comparison plots generated.")

    # --------------------------------------------------
    # 14. COMPLETE ANALYSIS
    # --------------------------------------------------

    def run_analysis(self):

        self.load_all_datasets()

        performance = self.calculate_performance()

        comparison = self.compare_at_identical_cl()

        self.save_results(performance, comparison)

        self.generate_comparison_plots(comparison)

        print("\nMAXIMUM SAMPLED L/D RESULTS")
        print(performance.to_string(index=False))

        print("\nIDENTICAL CL DRAG COMPARISON")
        print(comparison.to_string(index=False))

        print("\nXFLR5 WING ANALYSIS COMPLETED.")

        return performance, comparison
