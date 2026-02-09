import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
import warnings
import os
warnings.filterwarnings('ignore')
class FraudFeatureEngineer:
    def __init__(self, df):
        self.df = df.copy()
        self.v_columns = [f'V{i}' for i in range(1, 29)]
    def create_time_features(self):
        self.df['Time_hours'] = self.df['Time'] / 3600
        self.df['Hour_of_day'] = self.df['Time_hours'] % 24
        self.df['Day'] = (self.df['Time'] / 86400).astype(int)
        self.df['Hour_sin'] = np.sin(2 * np.pi * self.df['Hour_of_day'] / 24)
        self.df['Hour_cos'] = np.cos(2 * np.pi * self.df['Hour_of_day'] / 24)
        self.df['Is_business_hours'] = self.df['Hour_of_day'].between(9, 17).astype(int)
        self.df['Is_late_night'] = (
            (self.df['Hour_of_day'] >= 23) | (self.df['Hour_of_day'] <= 5)
        ).astype(int)
        return self
    def create_amount_features(self):
        self.df['Amount_log'] = np.log1p(self.df['Amount'])
        self.df['Amount_sqrt'] = np.sqrt(self.df['Amount'])
        self.df['Amount_cbrt'] = np.cbrt(self.df['Amount'])
        self.df['Is_zero_amount'] = (self.df['Amount'] == 0).astype(int)
        self.df['Is_high_amount'] = (
            self.df['Amount'] > self.df['Amount'].quantile(0.95)
        ).astype(int)
        mean = self.df['Amount'].mean()
        std = self.df['Amount'].std()
        self.df['Amount_zscore'] = (self.df['Amount'] - mean) / (std + 1e-8)
        return self
    def create_pca_aggregations(self):
        self.df['V_mean'] = self.df[self.v_columns].mean(axis=1)
        self.df['V_std'] = self.df[self.v_columns].std(axis=1)
        self.df['V_min'] = self.df[self.v_columns].min(axis=1)
        self.df['V_max'] = self.df[self.v_columns].max(axis=1)
        self.df['V_range'] = self.df['V_max'] - self.df['V_min']
        self.df['V_negative_count'] = (self.df[self.v_columns] < 0).sum(axis=1)
        return self
    def create_interactions(self):
        self.df['V1_V2'] = self.df['V1'] * self.df['V2']
        self.df['V3_V4'] = self.df['V3'] * self.df['V4']
        self.df['Amount_V_mean'] = self.df['Amount_log'] * self.df['V_mean']
        return self
    def create_anomaly_scores(self):
        scores = []
        for v in self.v_columns:
            med = self.df[v].median()
            mad = (self.df[v] - med).abs().median()
            scores.append((self.df[v] - med).abs() / (mad + 1e-8))
        self.df['Anomaly_score'] = np.mean(scores, axis=0)
        self.df['Is_high_anomaly'] = (
            self.df['Anomaly_score'] > self.df['Anomaly_score'].quantile(0.95)
        ).astype(int)
        return self
    def create_composite_risk_score(self):
        self.df['Risk_score'] = (
            self.df['Is_high_amount'] * 3
            + self.df['Is_late_night'] * 2
            + self.df['Is_high_anomaly'] * 4
        )

        self.df['Risk_score_normalized'] = (
            (self.df['Risk_score'] - self.df['Risk_score'].min())
            / (self.df['Risk_score'].max() - self.df['Risk_score'].min() + 1e-8)
        ) * 100
        return self
    def scale_features(self, method='robust'):
        exclude = ['Time', 'Amount', 'Class'] + self.v_columns
        cols = [c for c in self.df.columns if c not in exclude]
        scaler = (
            RobustScaler() if method == 'robust'
            else StandardScaler() if method == 'standard'
            else MinMaxScaler()
        )
        self.df[cols] = scaler.fit_transform(self.df[cols])
        return self
    def execute_pipeline(self, scale=True, scale_method='robust'):
        self.create_time_features()
        self.create_amount_features()
        self.create_pca_aggregations()
        self.create_interactions()
        self.create_anomaly_scores()
        self.create_composite_risk_score()
        if scale:
            self.scale_features(scale_method)
        return self.df
if __name__ == "__main__":
    DATA_PATH = r"C:\Users\Acer\PycharmProjects\PythonProject\creditcard - Copy.csv"
    print("Working directory:", os.getcwd())
    print("Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    df.drop_duplicates(inplace=True)
    df.fillna(df.select_dtypes(np.number).median(), inplace=True)
    df['Class'] = df['Class'].astype(int)
    print("Original shape:", df.shape)
    fe = FraudFeatureEngineer(df)
    df_engineered = fe.execute_pipeline()
    print("Engineered shape:", df_engineered.shape)
    print("New features:", df_engineered.shape[1] - df.shape[1])
    print("\nSample rows:")
    print(df_engineered.head())
    OUTPUT_PATH = r"C:\Users\Acer\PycharmProjects\PythonProject\creditcard_engineered.csv"
    df_engineered.to_csv(OUTPUT_PATH, index=False)
    print("\nFeature engineering completed successfully.")
    print("Saved to:", OUTPUT_PATH)
