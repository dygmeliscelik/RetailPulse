import numpy as np
import pandas as pd
from analytics.sales_analysis import SalesAnalyzer

class SalesStatistics:
    def __init__(self, sales_df):
        self.sales = sales_df


    def calculate_order_totals(self):
        self.order_totals = (
            self.sales.groupby("order_id")["net_revenue"].sum()

        )
        return self.order_totals
    def get_mean_order_value(self):
        return np.mean(self.order_totals)
    def get_median_order_value(self):
        return np.median(self.order_totals)

    def get_order_std(self):
        return np.std(self.order_totals)

    def get_max_order_value(self):
        return np.max(self.order_totals)

    def get_min_order_value(self):
        return np.min(self.order_totals)

    def get_25th_percentile(self):
        return np.percentile(self.order_totals, 25)
    def get_75th_percentile(self):
        return np.percentile(self.order_totals, 75)
    def get_total_sales(self):
        return np.sum(self.order_totals)


       
       
    
        
