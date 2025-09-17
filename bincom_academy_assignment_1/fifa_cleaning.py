import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("fifa21 raw data v2.csv", low_memory=False)


# --------------------------------
# 1. Clean and convert Height 
def convert_height(h):
    if isinstance(h, str):
        if "cm" in h:  
            return float(h.replace("cm", "").strip())
        elif "'" in h: 
            try:
                feet, inches = h.split("'")
                return int(feet) * 30.48 + int(inches) * 2.54
            except:
                return None
    return None

df["Height_cm"] = df["Height"].apply(convert_height)
print("Height_cm in df?", "Height_cm" in df.columns)

# Convert weight like "77kg" or "183lbs" into kilograms
def convert_weight(w):
    try:
        if isinstance(w, str):
            if "kg" in w:  
                return float(w.replace("kg", "").strip())
            elif "lbs" in w: 
                return float(w.replace("lbs", "").strip()) * 0.453592  # Convert lbs to kg
        return None
    except Exception as e:
        print(f"Error converting weight: {w}, Error: {e}")
        return None

# Apply the updated weight conversion function
df["Weight_kg"] = df["Weight"].apply(convert_weight)
print("weight_kg in df?", "Weight_kg" in df.columns)


#-------------------------------------------------

# 2) Remove newline characters in ALL text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.replace(r"\s*\n\s*", " ", regex=True).str.strip()


#--------------------------------------------------

# 3. Players in same club > 10 years
df["Joined"] = pd.to_datetime(df["Joined"], errors="coerce")
df["YearsAtClub"] = 2021 - df["Joined"].dt.year
#long_term_players = df[df["YearsAtClub"] >= 20]
long_term_players = df[df["Joined"].notna() & ((pd.Timestamp("today") - df["Joined"]).dt.days > 3650)]
print("\n Players in same club for more than 10 years:\n")
print(long_term_players[["Name", "LongName", "Club", "Joined", "YearsAtClub"]].head(10))


#----------------------------------------------------

# 4. Clean Money Columns (Value, Wage, Release Clause)
def convert_money(val):
    if pd.isna(val):
        return None
    val = val.replace("€","").replace(",","").strip()
    if "M" in val:
        return float(val.replace("M","")) * 1_000_000
    elif "K" in val:
        return float(val.replace("K","")) * 1_000
    else:
        return float(val)

df["Value_num"] = df["Value"].apply(convert_money)
df["Wage_num"] = df["Wage"].apply(convert_money)
df["Release Clause_num"] = df["Release Clause"].apply(convert_money)

print("Value_num in df?", "Value_num" in df.columns)
print("Wage_num in df?", "Wage_num" in df.columns)
print("Release Clause_num in df?", "Release Clause_num" in df.columns)


#-------------------------------------------------------
# 5. Clean Star Ratings (remove *) 
def clean_star_rating(val):
    if pd.isna(val):
        return None
    val = str(val).replace("*", "").strip()
    if "★" in val:
        return val.count("★")
    elif val.isdigit():
        return float(val)
    return None
for col in ["Skill Moves", "Weak Foot", "International Reputation"]:
    if col in df.columns:
        df[col + "_num"] = df[col].apply(clean_star_rating)


#-------------------------------------------------------------

# 6. Valuable but underpaid players 
if {"Value_num", "Wage_num"} <= set(df.columns):
    value_cutoff = df["Value_num"].quantile(0.90)   # top 10% value
    wage_cutoff = df["Wage_num"].quantile(0.30)     # bottom 30% wage

    underpaid = df[(df["Value_num"] >= value_cutoff) & (df["Wage_num"] <= wage_cutoff)]
    print("\nHighly valuable but underpaid players:\n")
    print(underpaid[["Name", "LongName", "Club", "Value_num", "Wage_num"]].head(10))
else:
    print("\n Skipping underpaid detection — missing Value_num/Wage_num.")


#-----------------------------------------------------------------

# Save Cleaned Dataset 
df.to_csv("fifa21_cleaned.csv", index=False)
print("\n Cleaned FIFA dataset saved to 'fifa21_cleaned.csv'\n")


# --- Show First 10 Rows of Cleaned Data ---
print("\n First 15 rows of cleaned FIFA dataset:\n")
print(df.head(15)[[c for c in ["Name","LongName","Club","Height","Height_cm","Weight","Weight_kg","Value","Value_num","Wage","Wage_num","Release Clause","Release Clause_num"] if c in df.columns]])




# Scatter Plot (Value vs Wage)
plt.figure(figsize=(10, 6))
plt.scatter(df["Wage_num"], df["Value_num"], alpha=0.4)
plt.xlabel("Wage (€)", fontsize=12)
plt.ylabel("Value (€)", fontsize=12)
plt.title("FIFA 21: Value vs Wage", fontsize=14)
plt.grid(True)
plt.show()

