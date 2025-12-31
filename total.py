import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ======================
# تنظیمات اولیه
# ======================
np.random.seed(42)
months = 100
variables = [
    'advantage', 'tech_readiness', 'financial_resources',
    'market_attractiveness', 'competitor_behavior', 'economic_cycle',
    'market_sentiment', 'potential_market_share', 'p', 'q'
]

# جدول همبستگی (weights)
weights = pd.DataFrame([
    [1, 0.2, 0.2, 0.2, 0.2, 0.0, 0.2, 0.6, 0.3, 0.2],
    [0.6,1,0.5,0.3,0.2,0.0,0.2,0.5,0.3,0.2],
    [0.5,0.6,1,0.4,-0.2,0.0,0.2,0.6,0.3,0.2],
    [0.4,0.3,0.4,1,0.5,0.0,0.6,0.7,0.3,0.3],
    [-0.3,0.2,-0.2,0.5,1,0.0,0.4,-0.4,-0.2,0.5],
    [0.2,0.4,0.5,0.5,0.4,1,0.3,0.4,0.3,0.2],
    [0.3,0.2,0.2,0.6,0.4,0.0,1,0.5,0.5,0.4],
    [0.6,0.5,0.6,0.7,0.6,0.4,0.5,1,0.2,0.4],
    [0.4,0.3,0.3,0.3,0.2,0.0,0.5,0.2,1,0.6],
    [0.3,0.2,0.2,0.3,0.5,0.0,0.4,0.5,0.6,1]
], columns=variables, index=variables)

# گرفتن سناریو از کاربر (انگلیسی، چند خطی)
scenario_dict = {1: "calm", 2: "growth", 3: "recession", 4: "volatile"}
while True:
    try:
        scenario = int(input(
            "Please enter the market scenario:\n"
            "1: Calm\n"
            "2: Growth\n"
            "3: Volatile\n"
            "4: Recession\n"
            "Your choice: "
        ))
        if scenario in scenario_dict:
            scenario_name = scenario_dict[scenario]
            break
        else:
            print("Please enter a valid number (1 to 4).")
    except:
        print("Please enter a valid number (1 to 4).")
# ======================
# مقداردهی اولیه ماه اول
# ======================
data = pd.DataFrame(index=range(months), columns=variables)
for var in variables[:-2]:
    data.loc[0, var] = np.clip(np.random.normal(0.5,0.1),0,1)

# p و q ماه اول
data.loc[0, 'p'] = np.clip(np.random.normal(0.02,0.005),0.01,0.03)
data.loc[0, 'q'] = np.clip(np.random.normal(0.4,0.05),0.3,0.5)

# ======================
# تعریف بلوک های رفتاری
# ======================
def generate_block(prev, length, trend='flat', amplitude=0.02, lower=0, upper=1):
    t = np.arange(length)
    if trend=='flat':
        block = prev + np.random.normal(0, amplitude, length)
    elif trend=='up':
        block = prev + (t/length)*amplitude + np.random.normal(0, amplitude/2, length)
    elif trend=='down':
        block = prev - (t/length)*amplitude + np.random.normal(0, amplitude/2, length)
    elif trend=='oscillate':
        block = prev + np.sin(t/length*2*np.pi)*amplitude + np.random.normal(0, amplitude/3, length)
    block = np.clip(block, lower, upper)  # کنترل محدوده
    return block

def generate_series(scenario_name, start_value, length=100, var_name=''):
    series = []
    current = start_value
    month = 0
    while month<length:
        # تعیین نوع بلوک بر اساس سناریو
        if scenario_name=='calm':
            trend='flat'
            amp=0.01
            blk_len = np.random.randint(5,15)
        elif scenario_name=='growth':
            blk_len = np.random.randint(5,15)
            trend='up' if month%20<10 else 'flat'
            amp=0.03
        elif scenario_name=='recession':
            blk_len = np.random.randint(5,15)
            trend='down' if month%20<10 else 'flat'
            amp=0.03
        elif scenario_name=='volatile':
            blk_len = np.random.randint(5,15)
            trend='oscillate'
            amp=0.05
        else:
            trend='flat'
            blk_len=10
            amp=0.02
        blk_len = min(blk_len, length-month)
        # کنترل محدوده برای p و q
        if var_name=='p':
            lower, upper = 0.01, 0.03
        elif var_name=='q':
            lower, upper = 0.3, 0.5
        else:
            lower, upper = 0,1
        block = generate_block(current, blk_len, trend=trend, amplitude=amp, lower=lower, upper=upper)
        series.extend(block)
        current = block[-1]
        month += blk_len
    return np.array(series[:length])

# ======================
# ایجاد داده‌ها
# ======================
for var in variables[:-2]:
    data[var] = generate_series(scenario_name, data.loc[0,var], length=months, var_name=var)

# p و q
data['p'] = generate_series(scenario_name, data.loc[0,'p'], length=months, var_name='p')
data['q'] = generate_series(scenario_name, data.loc[0,'q'], length=months, var_name='q')

# ======================
# ذخیره CSV
# ======================
# اضافه کردن ستون ماه و خانه گوشه خالی
data.insert(0, 'Month', range(1, months+1))
data.rename(columns={'Month':'XY'}, inplace=True)  # خانه گوشه خالی
data.to_csv('historical_data.csv', index=False)
print("داده‌ها ذخیره شدند: historical_data.csv")

# ======================
# رسم نمودار
# ======================
plt.figure(figsize=(14,10))
plt.subplot(3,1,1)
for var in variables[:4]:
    plt.plot(data[var], label=var)
plt.title('Variables 1-4')
plt.legend()

plt.subplot(3,1,2)
for var in variables[4:8]:
    plt.plot(data[var], label=var)
plt.title('Variables 5-8')
plt.legend()

plt.subplot(3,1,3)
plt.plot(data['p'], label='p', color='blue')
plt.plot(data['q'], label='q', color='red')
plt.title('p and q')
plt.legend()

plt.tight_layout()
plt.show()


import pandas as pd
import numpy as np
from prophet import Prophet
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt

def get_forecast_horizon():
    while True:
        try:
            n = int(input("تعداد ماه‌های آینده برای پیش‌بینی را وارد کنید: "))
            if n <= 0:
                print("عدد باید بزرگتر از صفر باشد.")
            else:
                return n
        except ValueError:
            print("لطفاً یک عدد صحیح وارد کنید.")

def build_forecast_prophet(df, target_cols, n_forecast):
    predictions = []
    metrics = {'R2': [], 'MSE': [], 'MAE': [], 'RMSE': []}

    dates = pd.date_range(start='2020-01-01', periods=len(df), freq='MS')

    for col in target_cols:
        series = df[col].values.astype(float)
        # smoothing ساده برای کاهش نویز
        series_smooth = pd.Series(series).rolling(window=3, min_periods=1).mean()

        df_prophet = pd.DataFrame({'ds': dates, 'y': series_smooth})

        # Prophet با yearly seasonality و فصل ماهانه اصلاح شده
        model = Prophet(
            yearly_seasonality=True, 
            weekly_seasonality=False, 
            daily_seasonality=False, 
            seasonality_mode='additive'
        )
        model.add_seasonality(name='monthly', period=12, fourier_order=5)
        model.fit(df_prophet)

        # پیش‌بینی n ماه آینده
        last_date = df_prophet['ds'].iloc[-1]
        future_dates = pd.date_range(start=last_date + pd.offsets.MonthBegin(1), periods=n_forecast, freq='MS')
        future = pd.DataFrame({'ds': future_dates})
        forecast = model.predict(future)
        preds = forecast['yhat'].values
        predictions.append(preds)

        # ارزیابی روی کل داده
        forecast_full = model.predict(df_prophet[['ds']])
        y_true = df_prophet['y']
        y_pred = forecast_full['yhat']

        r2 = r2_score(y_true, y_pred)
        mse = mean_squared_error(y_true, y_pred)
        mae = mean_absolute_error(y_true, y_pred)
        rmse = np.sqrt(mse)

        metrics['R2'].append(r2)
        metrics['MSE'].append(mse)
        metrics['MAE'].append(mae)
        metrics['RMSE'].append(rmse)

    df_pred = pd.DataFrame(np.array(predictions).T, columns=target_cols)
    df_pred.insert(0, 'XY', range(1, n_forecast+1))
    df_pred.to_csv('predictions_prophet_all_variables.csv', index=False)
    print("\nپیش‌بینی با Prophet انجام شد و در فایل ذخیره شد: predictions_prophet_all_variables.csv\n")

    for i, col in enumerate(target_cols):
        print(f"{col}: R²={metrics['R2'][i]:.3f}, MSE={metrics['MSE'][i]:.3f}, MAE={metrics['MAE'][i]:.3f}, RMSE={metrics['RMSE'][i]:.3f}")

    # ------------------ رسم نمودار فقط برای ماه‌های پیش‌بینی ------------------
    plt.figure(figsize=(15, 10))
    for col in target_cols[:4]:
        plt.plot(df_pred['XY'], df_pred[col], '-', label=f"{col} Forecast")
    plt.title("Forecast of First Four Variables")
    plt.xlabel("Month (0 to Forecast Horizon)")
    plt.ylabel("Value")
    plt.xticks(range(0, n_forecast+1, 1))
    plt.legend()
    plt.show()

    if len(target_cols) >= 8:
        plt.figure(figsize=(15, 10))
        for col in target_cols[4:8]:
            plt.plot(df_pred['XY'], df_pred[col], '--', label=f"{col} Forecast")
        plt.title("Forecast of Second Four Variables")
        plt.xlabel("Month (0 to Forecast Horizon)")
        plt.ylabel("Value")
        plt.xlim(0, n_forecast)
        plt.legend()
        plt.show()

    if 'p' in target_cols and 'q' in target_cols:
        plt.figure(figsize=(10, 6))
        for col in ['p', 'q']:
            plt.plot(df_pred['XY'], df_pred[col], '--', label=f"{col} Forecast")
        plt.title("Forecast of p and q Variables")
        plt.xlabel("Month (0 to Forecast Horizon)")
        plt.ylabel("Value")
        plt.xlim(0, n_forecast)
        plt.legend()
        plt.show()
    return df_pred,metrics
# -----------------------------
# اجرا
# -----------------------------
df = pd.read_csv('historical_data.csv')
target_cols = df.columns.drop('XY')


n_forecast = get_forecast_horizon()
df_pred,metrics=build_forecast_prophet(df, target_cols, n_forecast)








import pandas as pd
import numpy as np
from scipy.stats import beta

# ---------------------------
# تنظیمات
num_samples = 1000  # تعداد نمونه های مونت کارلو
use_beta = False    # اگر True، از توزیع Beta استفاده می‌شود
# ---------------------------

# 1. خواندن فایل CSV اولیه
input_file = 'predictions_prophet_all_variables.csv'  # مسیر فایل CSV اولیه
df = pd.read_csv(input_file)

# استخراج نام متغیرها (غیر از ستون XY که ماه است)
variables = df.columns[1:]

# آماده‌سازی خروجی نمونه‌های مونت‌کارلو
mc_samples_list = []

for idx, row in df.iterrows():
    month = row['XY']
    for sample_idx in range(1, num_samples + 1):
        sample_row = {'Month': month, 'Sample': sample_idx}
        for var_idx, var in enumerate(variables):
            mean_val = row[var]
            if use_beta:
                # تبدیل میانگین به پارامترهای آلفا و بتا
                var_val = max(1e-3, min(1-1e-3, mean_val))  # جلوگیری از 0 یا 1
                v = 0.05  # واریانس فرضی کوچک
                alpha = ((1 - var_val)/v - 1/var_val) * var_val**2
                beta_param = alpha * (1/var_val - 1)
                if alpha <=0 or beta_param <=0:
                    alpha, beta_param = 2, 2
                sample_val = np.random.beta(alpha, beta_param)
            else:
                std_normal = metrics['RMSE'][var_idx]
                sample_val = np.random.normal(mean_val, std_normal)
                sample_val = min(max(sample_val, 0), 1)  # محدود کردن به [0,1]
            sample_row[var] = sample_val
        mc_samples_list.append(sample_row)

# خروجی 1: CSV نمونه‌های مونت‌کارلو
df_mc_samples = pd.DataFrame(mc_samples_list)
df_mc_samples.to_csv('monte_carlo_samples.csv', index=False)
print("CSV نمونه‌های مونت‌کارلو ذخیره شد: monte_carlo_samples.csv")

# 2. محاسبه جدول نهایی با میانگین متغیرها
df_final = df_mc_samples.groupby('Month')[variables].mean().reset_index()

# خروجی 2: CSV جدول نهایی
df_final.to_csv('monte_carlo_final.csv', index=False)
print("CSV جدول نهایی ذخیره شد: monte_carlo_final.csv")



import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Monte Carlo output file
df_mc = pd.read_csv("monte_carlo_samples.csv")

# Select a variable for analysis
variable = df_mc.columns[2]  # Assume: first variable after Month and Sample
print("Selected variable:", variable)

# ----------------------------
# 1. Histogram of simulated data
plt.hist(df_mc[variable], bins=50, edgecolor="black", alpha=0.7)
plt.title(f"Distribution of Simulated Values - {variable}")
plt.xlabel("Value")
plt.ylabel("Count")
plt.show()

# ----------------------------
# 2. Compute 95% confidence interval for each month
summary = df_mc.groupby("Month")[variable].agg(
    mean="mean",
    lower=lambda x: np.percentile(x, 2.5),
    upper=lambda x: np.percentile(x, 97.5)
).reset_index()

# ----------------------------
# 3. Line plot of mean + confidence interval
plt.plot(summary["Month"], summary["mean"], label="Predicted Mean")
plt.fill_between(summary["Month"], summary["lower"], summary["upper"],
                 color="lightblue", alpha=0.5, label="95% Confidence Interval")
plt.title(f"Mean and Confidence Interval - {variable}")
plt.xlabel("Month")
plt.ylabel("Value")
plt.legend(loc='upper right')  # Move legend to the upper right
plt.show()

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import pandas as pd

# خواندن داده‌ها
df = pd.read_csv('monte_carlo_final.csv')

# تعریف متغیرهای فازی (ورودی‌ها)
advantage = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'advantage')
tech_readiness = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'tech_readiness')
financial_resources = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'financial_resources')
market_attractiveness = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'market_attractiveness')
competitor_behavior = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'competitor_behavior')
economic_cycle = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'economic_cycle')
market_sentiment = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'market_sentiment')
potential_market_share = ctrl.Antecedent(np.arange(0, 1.01, 0.01), 'potential_market_share')

# تعریف متغیر خروجی
probability = ctrl.Consequent(np.arange(0, 101, 1), 'probability')

# توابع عضویت برای متغیرهای ورودی
# advantage
advantage['ضعیف'] = fuzz.trimf(advantage.universe, [0, 0, 0.4])
advantage['متوسط'] = fuzz.trimf(advantage.universe, [0.3, 0.5, 0.7])
advantage['قوی'] = fuzz.trimf(advantage.universe, [0.6, 1, 1])

# tech_readiness
tech_readiness['پایین'] = fuzz.trimf(tech_readiness.universe, [0, 0, 0.3])
tech_readiness['متوسط'] = fuzz.trimf(tech_readiness.universe, [0.2, 0.5, 0.8])
tech_readiness['بالا'] = fuzz.trimf(tech_readiness.universe, [0.7, 1, 1])

# financial_resources
financial_resources['محدود'] = fuzz.trimf(financial_resources.universe, [0, 0, 0.35])
financial_resources['کافی'] = fuzz.trimf(financial_resources.universe, [0.25, 0.5, 0.75])
financial_resources['غنی'] = fuzz.trimf(financial_resources.universe, [0.65, 1, 1])

# market_attractiveness
market_attractiveness['کم'] = fuzz.trimf(market_attractiveness.universe, [0, 0, 0.4])
market_attractiveness['متوسط'] = fuzz.trimf(market_attractiveness.universe, [0.3, 0.5, 0.7])
market_attractiveness['زیاد'] = fuzz.trimf(market_attractiveness.universe, [0.6, 1, 1])

# competitor_behavior
competitor_behavior['منفعل'] = fuzz.trimf(competitor_behavior.universe, [0, 0, 0.35])
competitor_behavior['متوسط'] = fuzz.trimf(competitor_behavior.universe, [0.25, 0.5, 0.75])
competitor_behavior['تهاجمی'] = fuzz.trimf(competitor_behavior.universe, [0.65, 1, 1])

# economic_cycle
economic_cycle['رکود'] = fuzz.trimf(economic_cycle.universe, [0, 0, 0.4])
economic_cycle['ثبات'] = fuzz.trimf(economic_cycle.universe, [0.3, 0.5, 0.7])
economic_cycle['رونق'] = fuzz.trimf(economic_cycle.universe, [0.6, 1, 1])

# market_sentiment
market_sentiment['منفی'] = fuzz.trimf(market_sentiment.universe, [0, 0, 0.35])
market_sentiment['خنثی'] = fuzz.trimf(market_sentiment.universe, [0.25, 0.5, 0.75])
market_sentiment['مثبت'] = fuzz.trimf(market_sentiment.universe, [0.65, 1, 1])

# potential_market_share
potential_market_share['کم'] = fuzz.trimf(potential_market_share.universe, [0, 0, 0.3])
potential_market_share['متوسط'] = fuzz.trimf(potential_market_share.universe, [0.2, 0.5, 0.8])
potential_market_share['زیاد'] = fuzz.trimf(potential_market_share.universe, [0.7, 1, 1])

# توابع عضویت برای خروجی
probability['بسیار کم'] = fuzz.trimf(probability.universe, [0, 0, 20])
probability['کم'] = fuzz.trimf(probability.universe, [10, 25, 40])
probability['متوسط'] = fuzz.trimf(probability.universe, [30, 50, 70])
probability['زیاد'] = fuzz.trimf(probability.universe, [60, 75, 90])
probability['بسیار زیاد'] = fuzz.trimf(probability.universe, [80, 100, 100])

# تعریف قواعد فازی
rules = [
    # قواعد اصلی
    ctrl.Rule(advantage['ضعیف'] & market_attractiveness['زیاد'], probability['بسیار زیاد']),
    ctrl.Rule(advantage['ضعیف'] & competitor_behavior['تهاجمی'], probability['بسیار زیاد']),
    ctrl.Rule(financial_resources['محدود'] & market_attractiveness['زیاد'], probability['بسیار زیاد']),
    ctrl.Rule(tech_readiness['پایین'] & economic_cycle['رونق'], probability['زیاد']),
    ctrl.Rule(market_attractiveness['زیاد'] & potential_market_share['زیاد'], probability['زیاد']),
    ctrl.Rule(competitor_behavior['تهاجمی'] & economic_cycle['رونق'], probability['زیاد']),
    ctrl.Rule(advantage['قوی'] & financial_resources['غنی'], probability['بسیار کم']),
    ctrl.Rule(advantage['قوی'] & tech_readiness['بالا'], probability['کم']),
    ctrl.Rule(market_attractiveness['کم'] & economic_cycle['رکود'], probability['کم']),
    ctrl.Rule(financial_resources['غنی'] & tech_readiness['بالا'], probability['بسیار کم']),
    
    # قواعد جدید برای market_sentiment
    ctrl.Rule(market_sentiment['مثبت'] & market_attractiveness['زیاد'], probability['زیاد']),
    ctrl.Rule(market_sentiment['مثبت'] & economic_cycle['رونق'], probability['زیاد']),
    ctrl.Rule(market_sentiment['منفی'] & economic_cycle['رکود'], probability['کم']),
    ctrl.Rule(market_sentiment['منفی'] & advantage['قوی'], probability['کم'])
]

# ایجاد سیستم کنترل
prob_ctrl = ctrl.ControlSystem(rules)
prob_system = ctrl.ControlSystemSimulation(prob_ctrl)

# محاسبه احتمال برای هر سطر
results = []
for index, row in df.iterrows():
    prob_system.input['advantage'] = row['advantage']
    prob_system.input['tech_readiness'] = row['tech_readiness']
    prob_system.input['financial_resources'] = row['financial_resources']
    prob_system.input['market_attractiveness'] = row['market_attractiveness']
    prob_system.input['competitor_behavior'] = row['competitor_behavior']
    prob_system.input['economic_cycle'] = row['economic_cycle']
    prob_system.input['market_sentiment'] = row['market_sentiment']
    prob_system.input['potential_market_share'] = row['potential_market_share']
    
    try:
        prob_system.compute()
        results.append(prob_system.output['probability'])
    except:
        results.append(0)  # در صورت خطا

# اضافه کردن نتایج به DataFrame
df['Probability of competitor entry (%)'] = results

# ذخیره نتایج
df.to_csv('monte_carlo_final_with_fuzzy_probability.csv', index=False)
print("پردازش فازی کامل شد و نتایج ذخیره شدند.")
print(f"دامنه احتمالات: {min(results):.2f}% تا {max(results):.2f}%")
print(f"میانگین احتمال: {np.mean(results):.2f}%")



import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import copy
import seaborn as sns

# -----------------------------
# ۱️⃣ خواندن فایل CSV و ساخت Month
# -----------------------------


print("wating")
df_master = pd.read_csv("monte_carlo_final_with_fuzzy_probability.csv")
df_master['Month'] = np.arange(1, len(df_master) + 1)
total_months = len(df_master)

# =============================
# ۲️⃣ TOPSIS
# =============================
df_topsis = df_master.copy()

criteria_cols = [ 
    "advantage","tech_readiness","financial_resources","market_attractiveness",
    "competitor_behavior","economic_cycle","market_sentiment",
    "potential_market_share","p","q"
]

weights = np.array([0.180,0.170,0.150,0.120,0.090,0.060,0.030,0.040,0.049,0.024])
criteria_type = np.array([1,1,1,1,-1,1,1,1,1,1])

X = df_topsis[criteria_cols].values
norm_X = X / np.sqrt((X**2).sum(axis=0))
V = norm_X * weights

ideal_pos = np.where(criteria_type==1, V.max(axis=0), V.min(axis=0))
ideal_neg = np.where(criteria_type==1, V.min(axis=0), V.max(axis=0))
S_pos = np.sqrt(((V - ideal_pos)**2).sum(axis=1))
S_neg = np.sqrt(((V - ideal_neg)**2).sum(axis=1))
C = S_neg / (S_pos + S_neg)

df_topsis["TOPSIS_Score"] = C
df_topsis["Rank"] = df_topsis["TOPSIS_Score"].rank(ascending=False)
best_month_topsis = int(df_topsis.loc[df_topsis["TOPSIS_Score"].idxmax(), "Month"])
print("✅ TOPSIS best month:", best_month_topsis)

print("\n--- TOPSIS Ranking ---")
print(df_topsis[["Month","TOPSIS_Score","Rank"]].sort_values("Rank").to_string(index=False))

contrib_df = pd.DataFrame(V*C[:,None], columns=criteria_cols)
contrib_df["Month"] = df_topsis["Month"]
contrib_df.set_index("Month").plot(kind="bar", stacked=True, figsize=(15,8))
plt.title("Contribution of Criteria in Monthly TOPSIS Score")
plt.xlabel("Month")
plt.ylabel("Criteria Contribution")
plt.legend(title="Criteria", bbox_to_anchor=(1.05,1), loc='upper left')
plt.tight_layout()
plt.show()

# =============================
# ۳️⃣ RAEI
# =============================
df_raei = df_master.copy()

ici_cols = ['advantage', 'tech_readiness', 'financial_resources']
oi_cols = ['market_attractiveness', 'potential_market_share', 'economic_cycle', 'market_sentiment']
ri_cols = ['competitor_behavior', 'Probability of competitor entry (%)']

ici_weights = [0.180,0.170,0.150]
oi_weights = [0.120,0.040,0.060,0.030]
ri_weights = [0.090,0.087]

def normalize_weights(weights):
    total = sum(weights)
    return [w/total for w in weights]

ici_w_local = normalize_weights(ici_weights)
oi_w_local = normalize_weights(oi_weights)
ri_w_local = normalize_weights(ri_weights)

df_raei['prob_entry'] = df_raei['Probability of competitor entry (%)']/100

def minmax_normalize(col):
    min_val, max_val = col.min(), col.max()
    if max_val==min_val:
        return pd.Series([0.5]*len(col), index=col.index)
    return (col - min_val)/(max_val - min_val)

for c in ici_cols + oi_cols + ['competitor_behavior', 'prob_entry']:
    source = df_raei['prob_entry'] if c=='prob_entry' else df_raei[c]
    df_raei[c+'_norm'] = minmax_normalize(source)

df_raei['OI'] = sum(df_raei[oi_cols[i]+'_norm']*oi_w_local[i] for i in range(len(oi_cols)))
df_raei['ICI'] = sum(df_raei[ici_cols[i]+'_norm']*ici_w_local[i] for i in range(len(ici_cols)))
df_raei['RI'] = df_raei['competitor_behavior_norm']*ri_w_local[0] + df_raei['prob_entry_norm']*ri_w_local[1]

gamma = 1.0
df_raei['RAEI'] = df_raei['OI']*df_raei['ICI'] / (1 + gamma*df_raei['RI'])

best_row_raei = df_raei.loc[df_raei['RAEI'].idxmax()]
best_month_raei = int(best_row_raei['Month'])
print("✅ RAEI best month:", best_month_raei)

print("\n--- RAEI Results ---")
print(df_raei[['Month','RAEI']].sort_values('RAEI', ascending=False).to_string(index=False))


plt.figure(figsize=(10,5))
plt.plot(df_raei['Month'], df_raei['RAEI'], marker='o', color='green', label='RAEI Score')
plt.scatter(best_month_raei, best_row_raei['RAEI'], color='red', s=100, label=f"Best Month ({best_month_raei})")
plt.xlabel("Month")
plt.ylabel("RAEI Score")
plt.title("Monthly RAEI Score Trend")
plt.grid(True)
plt.legend()
plt.show()
# =============================
# ۴️Cashflow
# =============================
df_npv = df_master.copy()

MarketSize = 100000
Price = 50
Cost = 20

df_master['Competitor_Entry'] = df_master['Probability of competitor entry (%)'] / 100
df_master['Effective_Market_Share'] = (df_master['potential_market_share'] *
                                       (1 + df_master['advantage'] - df_master['competitor_behavior'])).clip(0,1)

df_master['N_prev'] = 0.0
df_master['AR_t'] = 0.0
N_prev = 0.0
for i in range(len(df_master)):
    M_t = MarketSize * df_master.loc[i,'Effective_Market_Share']
    p = df_master.loc[i,'p']
    q = df_master.loc[i,'q']
    AR_t = 0.0 if M_t <= 0 else (p + q*(N_prev/M_t))*(1 - N_prev/M_t)
    df_master.loc[i,'AR_t'] = AR_t
    N_prev += AR_t * M_t
    if i+1 < len(df_master):
        df_master.loc[i+1,'N_prev'] = N_prev

df_master['CF_t'] = (Price - Cost) * MarketSize * df_master['Effective_Market_Share'] * df_master['AR_t'] * (1 - df_master['Competitor_Entry'])

print("\n--- CashFlow Ranking ---")
df_cf_sorted = df_master[["Month", "CF_t"]].sort_values("CF_t", ascending=False)
print(df_cf_sorted.to_string(index=False))

best_month_cf = int(df_master.loc[df_master['CF_t'].idxmax(), 'Month'])
print(f"✅ بهترین ماه بر اساس CashFlow_t: {best_month_cf}")

plt.figure(figsize=(10,5))
plt.plot(df_master['Month'], df_master['CF_t'], marker='o', color='blue', label='CashFlow_t')
plt.scatter(best_month_cf, df_master.loc[best_month_cf-1, 'CF_t'], color='red', s=100,
            label=f"Best Month ({best_month_cf})")
plt.xlabel("Month")
plt.ylabel("CashFlow_t")
plt.title("Monthly Product CashFlow")
plt.grid(True)
plt.legend()
plt.show()

# =============================
# ۵️⃣ Borda Count استاندارد
# =============================
print("\n📌 محاسبه Borda Count استاندارد...")

# رتبه‌بندی همه ماه‌ها برای هر معیار
def borda_scores(df, score_col):
    ranks = df[score_col].rank(ascending=False)
    # Borda: بهترین = total_months، دوم = total_months-1, ...
    return total_months - ranks + 1

# محاسبه امتیاز Borda برای هر معیار
topsis_borda = borda_scores(df_topsis, "TOPSIS_Score")
raei_borda = borda_scores(df_raei, "RAEI")
cf_borda = borda_scores(df_master, "CF_t")

# جمع Borda
borda_total = topsis_borda + raei_borda + cf_borda

# ماه نهایی
final_month = int(borda_total.idxmax() + 1)

# نمایش امتیاز Borda همه ماه‌ها
borda_df = pd.DataFrame({
    "Month": df_master['Month'],
    "TOPSIS_Borda": topsis_borda,
    "RAEI_Borda": raei_borda,
    "CF_Borda": cf_borda,
    "Total_Borda": borda_total
}).sort_values("Total_Borda", ascending=False)

print("\n--- Borda Count همه ماه‌ها ---")
print(borda_df.to_string(index=False))

print("\n✅ Final month (Borda Count استاندارد):", final_month)





# =============================
# ۶️⃣ Borda Countوزني
# =============================
print("\n⭐ Borda Count وزنی (پیشنهاد کاربر)")


weight_topsis = 0.4   # وزن روش TOPSIS (بهینه‌سازی کلی)
weight_raei = 0.3     # وزن روش RAEI (مدیریت ریسک)
weight_cf = 0.3       # وزن روش Cash Flow (جریان نقدی)

# ۲. محاسبه امتیاز بردا برای هر روش (همانند قبل)
topsis_borda = borda_scores(df_topsis, "TOPSIS_Score")
raei_borda = borda_scores(df_raei, "RAEI")
cf_borda = borda_scores(df_master, "CF_t")

# ۳. محاسبه امتیاز نهایی وزنی
weighted_borda = (topsis_borda * weight_topsis) + (raei_borda * weight_raei) + (cf_borda * weight_cf)

# ۴. پیدا کردن ماه برنده
df_weighted_borda = pd.DataFrame({
    "Month": df_master['Month'],
    "Weighted_Borda_Score": weighted_borda,
    "TOPSIS_Borda": topsis_borda,
    "RAEI_Borda": raei_borda,
    "CF_Borda": cf_borda
}).sort_values("Weighted_Borda_Score", ascending=False)

final_month_weighted = int(df_weighted_borda.iloc[0]["Month"])

# ۵. نمایش نتایج
print(f"\n✅ وزن‌های اختصاص داده شده:")
print(f"   - TOPSIS (بهینه‌سازی کلی): {weight_topsis}")
print(f"   - RAEI (مدیریت ریسک): {weight_raei}") 
print(f"   - Cash Flow (جریان نقدی): {weight_cf}")

print(f"\n✅ برنده نهایی با Borda وزنی: ماه {final_month_weighted}")
print(f"\n--- رتبه‌بندی نهایی (Borda وزنی) ---")
print(df_weighted_borda.to_string(index=False))

# ۶. مقایسه با روش استاندارد
print(f"\n🔍 مقایسه با روش استاندارد:")
print(f"   - روش استاندارد: ماه {final_month}")
print(f"   - روش وزنی: ماه {final_month_weighted}")

if final_month != final_month_weighted:
    print("   ⚠️ تفاوت وجود دارد! انتخاب به استراتژی شرکت بستگی دارد.")
else:
    print("   ✅ هر دو روش به نتیجه یکسانی رسیدند.")

import matplotlib.pyplot as plt

# 📊 Grouped Bar Chart for Weighted Borda Components (با رنگ‌های متمایز)
borda_weighted_components = df_weighted_borda[['Month','TOPSIS_Borda','RAEI_Borda','CF_Borda']]

colors = plt.cm.Set1.colors  # پالت آماده با رنگ‌های متمایز

borda_weighted_components.set_index('Month').plot(
    kind='bar',
    figsize=(14,7),
    color=colors[:3]  # فقط سه رنگ اول
)

plt.title("Contribution of Each Method to Weighted Borda Score")
plt.xlabel("Month")
plt.ylabel("Borda Points")
plt.legend(title="Methods")
plt.tight_layout()
plt.show()







# =============================
# ۶️⃣ تحلیل حساسیت 
# =============================
print("\n📌 شروع تحلیل حساسیت ...")

num_samples = 200
delta = 0.1

original_df = df_master.copy()
original_weights = weights.copy()
original_ici_weights = ici_weights.copy()
original_oi_weights = oi_weights.copy()
original_ri_weights = ri_weights.copy()

sensitivity_vars = (
    criteria_cols 
    + [f'topsis_w{i}' for i in range(len(weights))]  
    + ['ici_weight','oi_weight','ri_weight']        
)

# بازه‌های خاص برای p و q
ranges = {
    "p": (0.01, 0.03),
    "q": (0.3, 0.5)
}
# ذخیره تعداد نمونه‌هایی که ماه نهایی ثابت مانده
sensitivity_results = {var: 0 for var in sensitivity_vars}
counts_all = 0

for sample in range(num_samples):
    df_sens = original_df.copy()
    weights_sens = original_weights.copy()
    ici_w_sens = copy.deepcopy(original_ici_weights)
    oi_w_sens = copy.deepcopy(original_oi_weights)
    ri_w_sens = copy.deepcopy(original_ri_weights)

    for var in sensitivity_vars:
        df_sens_var = df_sens.copy()
        weights_var = weights_sens.copy()
        ici_w_var = copy.deepcopy(ici_w_sens)
        oi_w_var = copy.deepcopy(oi_w_sens)
        ri_w_var = copy.deepcopy(ri_w_sens)

        change = 1 + np.random.uniform(-delta, delta)

        # 🔹 تغییر متغیرها و وزن‌ها
        if var in criteria_cols:
            if var in ranges:  # اگر متغیر p یا q باشه
                var_min, var_max = ranges[var]
                delta_local = delta * (var_max - var_min)
                df_sens_var[var] = df_sens_var[var] + np.random.uniform(-delta_local, delta_local, size=len(df_sens_var))
            else:  # بقیه متغیرها
                df_sens_var[var] = df_sens_var[var] * (1 + np.random.uniform(-delta, delta, size=len(df_sens_var)))

        elif var.startswith("topsis_w"):   # 🔹 تغییر وزن‌های TOPSIS
            idx = int(var.replace("topsis_w",""))
            weights_var[idx] = weights_var[idx] * change
            weights_var = weights_var / weights_var.sum()   # نرمالایز

        elif var == 'ici_weight':          # 🔹 تغییر وزن‌های ICI
            ici_w_var = [w*change for w in ici_w_var]
            ici_w_var = np.array(ici_w_var) / sum(ici_w_var)

        elif var == 'oi_weight':           # 🔹 تغییر وزن‌های OI
            oi_w_var = [w*change for w in oi_w_var]
            oi_w_var = np.array(oi_w_var) / sum(oi_w_var)

        elif var == 'ri_weight':           # 🔹 تغییر وزن‌های RI
            ri_w_var = [w*change for w in ri_w_var]
            ri_w_var = np.array(ri_w_var) / sum(ri_w_var)

        # ================= TOPSIS =================
        X_s = df_sens_var[criteria_cols].values
        norm_X_s = X_s / np.sqrt((X_s**2).sum(axis=0))
        V_s = norm_X_s * weights_var
        ideal_pos_s = np.where(criteria_type==1, V_s.max(axis=0), V_s.min(axis=0))
        ideal_neg_s = np.where(criteria_type==1, V_s.min(axis=0), V_s.max(axis=0))
        S_pos_s = np.sqrt(((V_s - ideal_pos_s)**2).sum(axis=1))
        S_neg_s = np.sqrt(((V_s - ideal_neg_s)**2).sum(axis=1))
        C_s = S_neg_s / (S_pos_s + S_neg_s)
        topsis_borda_s = total_months - pd.Series(C_s).rank(ascending=False) + 1

        # ================= RAEI =================
        df_raei_s = df_sens_var.copy()
        df_raei_s['prob_entry'] = df_raei_s['Probability of competitor entry (%)']/100
        for c in ici_cols + oi_cols + ['competitor_behavior', 'prob_entry']:
            source = df_raei_s['prob_entry'] if c=='prob_entry' else df_raei_s[c]
            df_raei_s[c+'_norm'] = (source - source.min())/(source.max()-source.min() + 1e-6)
        ici_w_local_s = np.array(ici_w_var)/sum(ici_w_var)
        oi_w_local_s = np.array(oi_w_var)/sum(oi_w_var)
        ri_w_local_s = np.array(ri_w_var)/sum(ri_w_var)
        df_raei_s['OI'] = sum(df_raei_s[oi_cols[i]+'_norm']*oi_w_local_s[i] for i in range(len(oi_cols)))
        df_raei_s['ICI'] = sum(df_raei_s[ici_cols[i]+'_norm']*ici_w_local_s[i] for i in range(len(ici_cols)))
        df_raei_s['RI'] = df_raei_s['competitor_behavior_norm']*ri_w_local_s[0] + df_raei_s['prob_entry_norm']*ri_w_local_s[1]
        df_raei_s['RAEI'] = df_raei_s['OI']*df_raei_s['ICI'] / (1 + 1.0*df_raei_s['RI'])
        raei_borda_s = total_months - df_raei_s['RAEI'].rank(ascending=False) + 1

        # ================= CashFlow =================
        df_npv_s = df_sens_var.copy()
        df_npv_s['Competitor_Entry'] = df_npv_s['Probability of competitor entry (%)']/100
        df_npv_s['Effective_Market_Share'] = (df_npv_s['potential_market_share']*(1 + df_npv_s['advantage'] - df_npv_s['competitor_behavior'])).clip(0,1)
        df_npv_s['N_prev'] = 0.0
        df_npv_s['AR_t'] = 0.0
        N_prev_s = 0.0
        for i in range(len(df_npv_s)):
            M_t = df_npv_s.loc[i,'Effective_Market_Share'] * MarketSize
            p = df_npv_s.loc[i,'p']
            q = df_npv_s.loc[i,'q']
            AR_t = 0.0 if M_t<=0 else (p + q*(N_prev_s/M_t))*(1 - N_prev_s/M_t)
            df_npv_s.loc[i,'AR_t'] = AR_t
            N_prev_s += AR_t*M_t
            if i+1<len(df_npv_s):
                df_npv_s.loc[i+1,'N_prev'] = N_prev_s
        df_npv_s['Adjusted_Sales'] = df_npv_s['AR_t'] * MarketSize * df_npv_s['Effective_Market_Share'] * (1 - df_npv_s['Competitor_Entry'])
        df_npv_s['CashFlow_t'] = (Price - Cost) * df_npv_s['Adjusted_Sales']
        cf_borda_s = total_months - df_npv_s['CashFlow_t'].rank(ascending=False) + 1

        # ================= Borda Total =================
        borda_total_s = topsis_borda_s + raei_borda_s + cf_borda_s
        final_month_s = int(borda_total_s.idxmax() + 1)

        if final_month_s == final_month:
            sensitivity_results[var] += 1

# شاخص حساسیت
sensitivity_index = {var: 100 - (sensitivity_results[var]/num_samples*100) 
                     for var in sensitivity_vars}
sensitivity_index = dict(sorted(sensitivity_index.items(), key=lambda x: x[1], reverse=True))
sensitivity_df = pd.DataFrame.from_dict(sensitivity_index, orient='index', columns=['Sensitivity (%)'])
print("\n✅ شاخص حساسیت هر متغیر نسبت به ماه نهایی اصلی:")
print(sensitivity_df)

plt.figure(figsize=(12,6))
sns.barplot(x=sensitivity_df.index, y='Sensitivity (%)', data=sensitivity_df, palette='viridis')
plt.title("Sensitivity Index of Variables and Weights to Final Month")
plt.xticks(rotation=45)
plt.ylabel("Sensitivity (%)")
plt.xlabel("Variables / Weights")
plt.tight_layout()
plt.show()

