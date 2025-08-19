# print first 5 rows of the active sheet table as dataframe
df = app_api['active_sheet'].get_dataframe()
print(df.head())
# Example: set header names (directly)
app_api['active_sheet'].table.setHorizontalHeaderLabels(['t','signal','z'])