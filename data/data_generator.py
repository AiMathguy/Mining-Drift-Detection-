"""
Mining Equipment Predictive Maintenance Dataset Generator
=========================================================

Creates:

1. train.csv
   First 8 months of data

2. test.csv
   Remaining 4 months of data

3. kpi_definitions.csv
   KPI metadata dictionary

Example
-------
generator = MiningEquipmentDataGenerator(
    num_assets=200,
    frequency="4H",
    start_date="2025-06-01",
    end_date="2026-05-31",
    seed=42
)

generator.generate_and_save("output")
"""

import os
import numpy as np
import pandas as pd


class MiningEquipmentDataGenerator:

    def __init__(
        self,
        num_assets=100,
        frequency="4H",
        start_date="2025-06-01",
        end_date="2026-05-31",
        seed=42
    ):

        np.random.seed(seed)

        self.num_assets = num_assets
        self.frequency = frequency

        self.start_date = pd.Timestamp(start_date)
        self.end_date = pd.Timestamp(end_date)

        self.train_end = self.start_date + pd.DateOffset(months=8)

        self.equipment_types = {
            "Haul Truck": {
                "manufacturers": ["Caterpillar", "Komatsu"],
                "capacity": (150, 400)
            },
            "Excavator": {
                "manufacturers": ["Hitachi", "Caterpillar"],
                "capacity": (50, 250)
            },
            "Drill Rig": {
                "manufacturers": ["Sandvik", "Epiroc"],
                "capacity": (20, 80)
            },
            "Wheel Loader": {
                "manufacturers": ["Volvo", "Komatsu"],
                "capacity": (30, 120)
            },
            "Crusher": {
                "manufacturers": ["Metso", "Sandvik"],
                "capacity": (100, 500)
            },
            "Conveyor": {
                "manufacturers": ["Siemens", "FLSmidth"],
                "capacity": (50, 300)
            }
        }

        self.failure_codes = [
            "NONE",
            "BEARING_FAILURE",
            "HYDRAULIC_FAILURE",
            "ENGINE_OVERHEAT",
            "GEARBOX_FAILURE",
            "LUBRICATION_FAILURE"
        ]

        self.assets = self._create_assets()

    # =========================================================
    # Asset Creation
    # =========================================================

    def _create_assets(self):

        assets = []

        for i in range(self.num_assets):

            equipment_type = np.random.choice(
                list(self.equipment_types.keys())
            )

            manufacturer = np.random.choice(
                self.equipment_types[equipment_type]["manufacturers"]
            )

            cap_min, cap_max = self.equipment_types[equipment_type]["capacity"]

            design_life = np.random.randint(
                30000,
                70000
            )

            operating_hours = np.random.randint(
                500,
                int(design_life * 0.40)
            )

            asset = {
                "Equipment_ID": f"EQ_{i+1:04d}",
                "Equipment_Type": equipment_type,
                "Manufacturer": manufacturer,
                "Model_Number": f"M{np.random.randint(1000,9999)}",
                "Rated_Capacity_Tons": np.random.randint(
                    cap_min,
                    cap_max
                ),
                "Design_Life_Hours": design_life,
                "Operating_Hours": operating_hours
            }

            assets.append(asset)

        return assets

    # =========================================================
    # Health State
    # =========================================================

    def get_health_state(self, health_index):

        if health_index >= 80:
            return "Healthy"

        elif health_index >= 60:
            return "Warning"

        elif health_index >= 40:
            return "Critical"

        return "Failure_Risk"

    # =========================================================
    # Failure Logic
    # =========================================================

    def determine_failure(self, health_index):

        if health_index > 35:
            return "NONE"

        return np.random.choice(
            self.failure_codes[1:]
        )

    # =========================================================
    # KPI Dictionary
    # =========================================================

    def create_kpi_dictionary(self):

        kpis = [

            ["Timestamp","Record Timestamp","datetime","Metadata"],
            ["Equipment_ID","Equipment Identifier","string","Metadata"],
            ["Equipment_Type","Equipment Category","string","Metadata"],
            ["Manufacturer","Manufacturer","string","Metadata"],
            ["Model_Number","Model Number","string","Metadata"],

            ["Rated_Capacity_Tons","Rated Capacity","tons","Asset"],
            ["Design_Life_Hours","Expected Lifetime","hours","Asset"],
            ["Operating_Hours","Accumulated Runtime","hours","Asset"],
            ["Equipment_Age_Years","Age","years","Asset"],

            ["Load_Percentage","Equipment Load","%","Operations"],
            ["Engine_RPM","Engine Speed","rpm","Operations"],
            ["Fuel_Rate_L_hr","Fuel Consumption","L/hr","Operations"],
            ["Hydraulic_Pressure_bar","Hydraulic Pressure","bar","Operations"],
            ["Cycle_Count","Operation Cycles","count","Operations"],
            ["Operating_Mode","Current Mode","string","Operations"],

            ["Bearing_Temp_C","Bearing Temperature","°C","Condition"],
            ["Gearbox_Temp_C","Gearbox Temperature","°C","Condition"],
            ["Vibration_RMS_mm_s","Vibration Level","mm/s","Condition"],
            ["Misalignment_Index","Alignment Score","index","Condition"],

            ["Oil_Particles_ppm","Particle Contamination","ppm","Lubrication"],
            ["Oil_Water_Content_ppm","Water Contamination","ppm","Lubrication"],
            ["Metal_Wear_ppm","Wear Metals","ppm","Lubrication"],

            ["Battery_Voltage","Battery Voltage","V","Electrical"],
            ["Brake_Wear_Percent","Brake Wear","%","Mechanical"],
            ["Tire_Wear_Percent","Tire Wear","%","Mechanical"],

            ["Ambient_Temp_C","Ambient Temperature","°C","Environment"],
            ["Dust_Concentration_mg_m3","Dust Level","mg/m3","Environment"],
            ["Humidity_Percent","Humidity","%","Environment"],

            ["Thermal_Delta","Bearing-Ambient Delta","°C","Derived"],
            ["Health_Index","Equipment Health","0-100","Derived"],

            ["Failure_Code","Failure Category","string","Target"],
            ["RUL_linear","Remaining Useful Life","hours","Target"],
            ["RUL_capped","Adjusted Remaining Life","hours","Target"],
            ["Health_State","Health Category","string","Target"]
        ]

        return pd.DataFrame(
            kpis,
            columns=[
                "KPI_Name",
                "Description",
                "Unit",
                "Category"
            ]
        )

    # =========================================================
    # Generate Equipment Record
    # =========================================================

    def generate_record(
        self,
        timestamp,
        asset
    ):

        # ---------------------------
        # Equipment Degradation
        # ---------------------------

        asset["Operating_Hours"] += np.random.uniform(
            1,
            8
        )

        life_ratio = (
            asset["Operating_Hours"] /
            asset["Design_Life_Hours"]
        )

        equipment_age_years = (
            asset["Operating_Hours"] /
            4000
        )

        # ---------------------------
        # Operations
        # ---------------------------

        load_pct = np.clip(
            np.random.normal(
                65 + life_ratio * 10,
                10
            ),
            20,
            100
        )

        engine_rpm = (
            1500 +
            load_pct * 8 +
            np.random.normal(0, 40)
        )

        fuel_rate = (
            20 +
            load_pct * 0.7 +
            life_ratio * 20 +
            np.random.normal(0, 2)
        )

        hydraulic_pressure = (
            320 -
            life_ratio * 70 +
            np.random.normal(0, 5)
        )

        cycle_count = int(
            asset["Operating_Hours"] *
            np.random.uniform(0.8, 1.2)
        )

        operating_mode = np.random.choice(
            [
                "Idle",
                "Loading",
                "Hauling",
                "Drilling"
            ],
            p=[0.1, 0.3, 0.45, 0.15]
        )

        # ---------------------------
        # Condition Monitoring
        # ---------------------------

        vibration = (
            1.5 +
            life_ratio * 8 +
            np.random.normal(0, 0.3)
        )

        misalignment = (
            vibration * 0.8 +
            np.random.normal(0, 0.1)
        )

        bearing_temp = (
            50 +
            load_pct * 0.45 +
            life_ratio * 30 +
            vibration * 2
        )

        gearbox_temp = (
            45 +
            load_pct * 0.35 +
            life_ratio * 20 +
            vibration
        )

        oil_particles = (
            200 +
            life_ratio * 2500 +
            vibration * 100 +
            np.random.normal(0, 50)
        )

        oil_water = (
            50 +
            life_ratio * 500 +
            np.random.normal(0, 10)
        )

        metal_wear = (
            10 +
            vibration * 5 +
            life_ratio * 150
        )

        battery_voltage = (
            24 -
            life_ratio * 1.5 +
            np.random.normal(0, 0.1)
        )

        brake_wear = np.clip(
            life_ratio * 100 +
            np.random.normal(0, 2),
            0,
            100
        )

        tire_wear = np.clip(
            life_ratio * 100 +
            load_pct * 0.1 +
            np.random.normal(0, 2),
            0,
            100
        )

        # ---------------------------
        # Environment
        # ---------------------------

        ambient_temp = np.random.normal(
            28,
            5
        )

        dust = np.random.normal(
            180 + load_pct,
            20
        )

        humidity = np.random.uniform(
            20,
            80
        )

        thermal_delta = (
            bearing_temp -
            ambient_temp
        )

        # ---------------------------
        # Health Score
        # ---------------------------

        degradation_score = (
            0.25 * (bearing_temp / 120)
            + 0.25 * (vibration / 10)
            + 0.20 * (metal_wear / 200)
            + 0.15 * (oil_particles / 3000)
            + 0.15 * (brake_wear / 100)
        )

        health_index = np.clip(
            100 - degradation_score * 100,
            0,
            100
        )

        # ---------------------------
        # RUL
        # ---------------------------

        rul_linear = max(
            0,
            asset["Design_Life_Hours"]
            - asset["Operating_Hours"]
        )

        rul_capped = (
            rul_linear *
            health_index /
            100
        )

        failure_code = self.determine_failure(
            health_index
        )

        health_state = self.get_health_state(
            health_index
        )

        return {

            "Timestamp": timestamp,

            "Equipment_ID": asset["Equipment_ID"],
            "Equipment_Type": asset["Equipment_Type"],
            "Manufacturer": asset["Manufacturer"],
            "Model_Number": asset["Model_Number"],

            "Rated_Capacity_Tons":
                asset["Rated_Capacity_Tons"],

            "Design_Life_Hours":
                round(asset["Design_Life_Hours"], 2),

            "Operating_Hours":
                round(asset["Operating_Hours"], 2),

            "Equipment_Age_Years":
                round(equipment_age_years, 2),

            "Load_Percentage":
                round(load_pct, 2),

            "Engine_RPM":
                round(engine_rpm, 2),

            "Fuel_Rate_L_hr":
                round(fuel_rate, 2),

            "Hydraulic_Pressure_bar":
                round(hydraulic_pressure, 2),

            "Cycle_Count":
                cycle_count,

            "Operating_Mode":
                operating_mode,

            "Bearing_Temp_C":
                round(bearing_temp, 2),

            "Gearbox_Temp_C":
                round(gearbox_temp, 2),

            "Vibration_RMS_mm_s":
                round(vibration, 2),

            "Misalignment_Index":
                round(misalignment, 2),

            "Oil_Particles_ppm":
                round(oil_particles, 2),

            "Oil_Water_Content_ppm":
                round(oil_water, 2),

            "Metal_Wear_ppm":
                round(metal_wear, 2),

            "Battery_Voltage":
                round(battery_voltage, 2),

            "Brake_Wear_Percent":
                round(brake_wear, 2),

            "Tire_Wear_Percent":
                round(tire_wear, 2),

            "Ambient_Temp_C":
                round(ambient_temp, 2),

            "Dust_Concentration_mg_m3":
                round(dust, 2),

            "Humidity_Percent":
                round(humidity, 2),

            "Thermal_Delta":
                round(thermal_delta, 2),

            "Failure_Code":
                failure_code,

            "RUL_linear":
                round(rul_linear, 2),

            "RUL_capped":
                round(rul_capped, 2),

            "Health_Index":
                round(health_index, 2),

            "Health_State":
                health_state
        }

    # =========================================================
    # Dataset Creation
    # =========================================================

    def generate_dataset(self):

        records = []

        timestamps = pd.date_range(
            start=self.start_date,
            end=self.end_date,
            freq=self.frequency
        )

        for timestamp in timestamps:

            for asset in self.assets:

                records.append(
                    self.generate_record(
                        timestamp,
                        asset
                    )
                )

        df = pd.DataFrame(records)

        df.sort_values(
            ["Timestamp", "Equipment_ID"],
            inplace=True
        )

        return df

    # =========================================================
    # Save Files
    # =========================================================

    def generate_and_save(
        self,
        output_folder="output"
    ):

        os.makedirs(
            output_folder,
            exist_ok=True
        )

        print("Generating dataset...")

        df = self.generate_dataset()

        train_df = df[
            df["Timestamp"] < self.train_end
        ].copy()

        test_df = df[
            df["Timestamp"] >= self.train_end
        ].copy()

        kpi_df = self.create_kpi_dictionary()

        train_file = os.path.join(
            output_folder,
            "train.csv"
        )

        test_file = os.path.join(
            output_folder,
            "test.csv"
        )

        kpi_file = os.path.join(
            output_folder,
            "kpi_definitions.csv"
        )

        train_df.to_csv(
            train_file,
            index=False
        )

        test_df.to_csv(
            test_file,
            index=False
        )

        kpi_df.to_csv(
            kpi_file,
            index=False
        )

        print("\nCompleted Successfully")
        print("-" * 50)

        print(
            f"Train Records : {len(train_df):,}"
        )

        print(
            f"Test Records  : {len(test_df):,}"
        )

        print(
            f"Total Records : {len(df):,}"
        )

        print(
            f"Assets        : {self.num_assets}"
        )

        print(
            f"Train File    : {train_file}"
        )

        print(
            f"Test File     : {test_file}"
        )

        print(
            f"KPI File      : {kpi_file}"
        )

        return train_df, test_df, kpi_df


# =============================================================
# MAIN
# =============================================================

if __name__ == "__main__":

    generator = MiningEquipmentDataGenerator(

        # Number of mining assets
        num_assets=200,

        # Hourly, 2H, 4H, 6H, Daily etc.
        frequency="4H",

        # Full year ending May 2026
        start_date="2025-06-01",
        end_date="2026-05-31",

        seed=42
    )

    train_df, test_df, kpi_df = (
        generator.generate_and_save(
            output_folder="."
        )
    )

    print("\nTrain Sample")
    print(train_df.head())