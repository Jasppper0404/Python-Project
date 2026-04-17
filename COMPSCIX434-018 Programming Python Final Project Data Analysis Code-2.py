## COMPSCIX434-018 Programming Python Final Report Data Analysis
## Part 1: Import Data and Clean Data
import csv
from datetime import datetime #Part 4 related
from collections import Counter # For Part 2
from collections import defaultdict # For Part 3
import matplotlib.pyplot as plt #For part 4
import re #For Part 4 Top 10 Required Skills（Regex + Counter + Bar Chart）
import os #For Part 4 Top 10 Required Skills（Regex + Counter + Bar Chart）
print("Matplotlib loaded successfully")

# Helper Functions (Module 2, Module 5, Module 8)
# These functions safely convert string data into proper types.

def safe_int(value):
    """Safely convert string to integer. Return None if invalid."""
    try:
        value = value.strip()
        if value == "":
            return None
        return int(value)
    except (ValueError, AttributeError):
        return None


def safe_float(value):
    """Safely convert string to float. Return None if invalid."""
    try:
        value = value.strip()
        if value == "":
            return None
        return float(value)
    except (ValueError, AttributeError):
        return None


def parse_date(date_str):
    """
    Safely parse multiple possible date formats.
    Converts string into datetime.date object.
    """
    try:
        date_str = date_str.strip()
        if date_str == "":
            return None

        formats = [
            "%Y-%m-%d",
            "%Y/%m/%d",
            "%m-%d-%Y",
            "%Y-%m-%d %H:%M:%S",
            "%m/%d/%Y"
        ]

        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue

        return None

    except AttributeError:
        return None
# Step 2.3：mean / median self identification function
def mean(numbers):
    """Return the average of a list of numbers."""
    return sum(numbers) / len(numbers) if numbers else None


def median(numbers):
    """Return the median of a list of numbers."""
    if not numbers:
        return None
    sorted_nums = sorted(numbers)
    n = len(sorted_nums)
    mid = n // 2
    if n % 2 == 1:
        return sorted_nums[mid]
    else:
        return (sorted_nums[mid - 1] + sorted_nums[mid]) / 2

# Step 3.1.2: Self build group_by function
def group_by(rows, group_key):
    """
    Group a list of dictionaries by a specific key.
    Returns: dict -> {group_value: [rows...]}
    """
    groups = defaultdict(list)
    for row in rows:
        groups[row[group_key]].append(row)
    return groups

# Load CSV File (Module 5)

filepath = r"C:\Users\ROG\Desktop\Ptthon\ai_job_dataset.csv" ## This is the unique presentation approach based on my computer environment, if there are any questions to run, please feel free to let me know. This File is completely operationable when I test

with open(filepath, "r", encoding="utf-8", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)
    rows = list(reader)

print("Columns:", header)
print("Total data rows:", len(rows))

# Create column index mapping (Module 4)

col_index = {col: i for i, col in enumerate(header)}

# Cleaning Rules Setup

VALID_REMOTE = {0, 50, 100}
VALID_EXPERIENCE = {"EN", "MI", "SE", "EX"}

clean_rows = []

dropped = {
    "missing_required": 0,
    "invalid_salary": 0,
    "invalid_remote": 0,
    "invalid_experience": 0,
    "invalid_years_experience": 0,
    "invalid_posting_date": 0
}

# Column indexes
idx_salary = col_index["salary_usd"]
idx_remote = col_index["remote_ratio"]
idx_exp = col_index["experience_level"]
idx_country = col_index["company_location"]
idx_posting = col_index["posting_date"]

idx_years = col_index["years_experience"]
idx_benefits = col_index["benefits_score"]
idx_desc_len = col_index["job_description_length"]
idx_deadline = col_index["application_deadline"]

# Data Cleaning Loop (Module 3)
for row in rows:

    # Step 1: Remove rows with missing required fields
    if (
        row[idx_salary].strip() == "" or
        row[idx_remote].strip() == "" or
        row[idx_exp].strip() == "" or
        row[idx_country].strip() == "" or
        row[idx_posting].strip() == ""
    ):
        dropped["missing_required"] += 1
        continue

    # Step 2: Convert data types
    salary = safe_int(row[idx_salary])
    remote_ratio = safe_int(row[idx_remote])
    exp_level = row[idx_exp].strip()
    country = row[idx_country].strip()
    posting_date = parse_date(row[idx_posting])

    years_experience = safe_int(row[idx_years])
    benefits_score = safe_float(row[idx_benefits])
    job_desc_len = safe_int(row[idx_desc_len])
    deadline_date = parse_date(row[idx_deadline])

    # Step 3: Remove invalid values
    if salary is None or salary <= 0:
        dropped["invalid_salary"] += 1
        continue

    if remote_ratio is None or remote_ratio not in VALID_REMOTE:
        dropped["invalid_remote"] += 1
        continue

    if exp_level not in VALID_EXPERIENCE:
        dropped["invalid_experience"] += 1
        continue

    if years_experience is not None and years_experience < 0:
        dropped["invalid_years_experience"] += 1
        continue

    if posting_date is None:
        dropped["invalid_posting_date"] += 1
        continue

    # Step 4: Fix minor mistakes (example: out-of-range benefit score)
    if benefits_score is not None and not (1 <= benefits_score <= 10):
        benefits_score = None

    # Save cleaned row as dictionary (Module 4)
    cleaned = {
    "salary_usd": salary,
    "remote_ratio": remote_ratio,
    "experience_level": exp_level,
    "company_location": country,
    "posting_date": posting_date,
    "years_experience": years_experience,
    "benefits_score": benefits_score,
    "job_description_length": job_desc_len,
    "application_deadline": deadline_date,
    "job_title": row[col_index["job_title"]].strip(),
    "company_name": row[col_index["company_name"]].strip(),
    "required_skills": row[col_index["required_skills"]].strip(),
}

    clean_rows.append(cleaned)

# Print Cleaning Results

print("\nClean rows:", len(clean_rows))
print("Dropped summary:", dropped)

if clean_rows:
    print("\nExample cleaned row:")
    print(clean_rows[0])
else:
    print("No valid rows after cleaning.")

## Part 2: Calculate descriptive statistics
# Step 2.1: Extract useful colume
salaries = [row["salary_usd"] for row in clean_rows]
experiences = [row["years_experience"] for row in clean_rows if row["years_experience"] is not None]
benefits = [row["benefits_score"] for row in clean_rows if row.get("benefits_score") is not None]

# Step 2.2：min / max / range
min_salary = min(salaries)
max_salary = max(salaries)
range_salary = max_salary - min_salary

min_exp = min(experiences)
max_exp = max(experiences)
range_exp = max_exp - min_exp

#Self function usage
avg_salary = mean(salaries)
med_salary = median(salaries)

avg_exp = mean(experiences)
med_exp = median(experiences)

#Step 2.4：Counts and sums（Counter + sum）
total_salary = sum(salaries)
exp_counter = Counter(experiences)

# benefits stats
avg_benefits = mean(benefits) if benefits else None
med_benefits = median(benefits) if benefits else None

# Sorted rankings
top10_jobs = sorted(clean_rows, key=lambda r: r["salary_usd"], reverse=True)[:10]
bottom10_jobs = sorted(clean_rows, key=lambda r: r["salary_usd"])[:10]

# Print Results
print("\n==============================")## Because scrame is dark and words are too small to recognise so I am using this presentation form to show my result more clear at here
print("Part 2: Descriptive Statistics")
print("==============================")

print("\n--- Salary (USD) ---")
print("Min:", min_salary)
print("Max:", max_salary)
print("Range:", range_salary)
print("Mean:", round(avg_salary, 2))
print("Median:", med_salary)
print("Sum:", total_salary)

print("\n--- Years of Experience ---")
print("Min:", min_exp)
print("Max:", max_exp)
print("Range:", range_exp)
print("Mean:", round(avg_exp, 2))
print("Median:", med_exp)
print("\nMost common years_experience (top 5):")
for exp_value, count in exp_counter.most_common(5):
    print("Years:", exp_value, "Count:", count)

if benefits:
    print("\n--- Benefits Score (optional) ---")
    print("Mean:", round(avg_benefits, 2))
    print("Median:", med_benefits)

print("\nTop 10 highest salary jobs:")
for job in top10_jobs:
    print(
        job.get("job_title", "N/A"),
        "|", job.get("company_location", "N/A"),
        "|", job.get("experience_level", "N/A"),
        "| remote:", job.get("remote_ratio", "N/A"),
        "| salary_usd:", job.get("salary_usd", "N/A")
    )

print("\nBottom 10 lowest salary jobs:")
for job in bottom10_jobs:
    print(job.get("job_title", "N/A"),
        "|", job.get("company_location", "N/A"),
        "|", job.get("experience_level", "N/A"),
        "| remote:", job.get("remote_ratio", "N/A"),
        "| salary_usd:", job.get("salary_usd", "N/A")
    )

## Part 3: Group-wise Statistics
#Step 3.1: group_by（defaultdict）
#Step 3.2：Group- by experience_level
exp_groups = group_by(clean_rows, "experience_level")
print("\n==============================")
print("Part 3: Group-wise Statistics")
print("==============================")
print("\n--- Group 1: Salary by experience_level ---")
exp_summary = []
for level, rows_in_group in exp_groups.items():
    salaries_g = [r["salary_usd"] for r in rows_in_group]
    count_g = len(salaries_g)
    sum_g = sum(salaries_g)
    min_g = min(salaries_g)
    max_g = max(salaries_g)
    range_g = max_g - min_g
    mean_g = mean(salaries_g)
    median_g = median(salaries_g)
    exp_summary.append({
        "experience_level": level,
        "count": count_g,
        "sum_salary": sum_g,
        "min_salary": min_g,
        "max_salary": max_g,
        "range_salary": range_g,
        "mean_salary": mean_g,
        "median_salary": median_g
    })
exp_summary_sorted = sorted(exp_summary, key=lambda x: x["mean_salary"], reverse=True)

for item in exp_summary_sorted:
    print(
        item["experience_level"],
        "| count:", item["count"],
        "| sum:", item["sum_salary"],              # ← 新增
        "| mean:", round(item["mean_salary"], 2),
        "| median:", item["median_salary"],
        "| min:", item["min_salary"],
        "| max:", item["max_salary"],
        "| range:", item["range_salary"]
    )

TOP_N = 5
print("\nTop 5 jobs by salary within each experience_level:")

for level, rows_in_group in exp_groups.items():
    top_jobs = sorted(rows_in_group, key=lambda r: r["salary_usd"], reverse=True)[:TOP_N]
    print(f"\n[{level}] Top {TOP_N} salaries:")
    for job in top_jobs:
        print(
            job.get("job_title", "N/A"),
            "|", job.get("company_location", "N/A"),
            "| remote:", job.get("remote_ratio", "N/A"),
            "| salary_usd:", job.get("salary_usd", "N/A")
        )
# Step 3.3：Group 2 - by company_location
print("\n--- Group 2: Salary by company_location (country) ---")
country_groups = group_by(clean_rows, "company_location") 
country_stats = {}
for country, rows_in_group in country_groups.items():
    salaries_c = [r["salary_usd"] for r in rows_in_group]
    country_stats[country] = {
        "count": len(salaries_c),
        "sum_salary": sum(salaries_c),
        "mean_salary": mean(salaries_c),
        "median_salary": median(salaries_c),
        "min_salary": min(salaries_c),
        "max_salary": max(salaries_c)
    }
# Step 3.4: Top 10 countries by avg salary
top_countries = sorted(
    country_stats.items(),
    key=lambda x: x[1]["mean_salary"],
    reverse=True
)[:10]
print("\nTop 10 countries by average salary:")
for country, stats in top_countries:
    print(
        country,
        "| count:", stats["count"],
        "| mean:", round(stats["mean_salary"], 2),
        "| median:", stats["median_salary"],
        "| min:", stats["min_salary"],
        "| max:", stats["max_salary"]
    )

# Step 3.5 Top 3 internal country Top 5 jobs
TOP_COUNTRY_N = 3
TOP_JOB_N = 5
print(f"\nTop {TOP_COUNTRY_N} countries: show top {TOP_JOB_N} jobs inside each country:")
for country, _ in top_countries[:TOP_COUNTRY_N]:
    rows_in_group = country_groups[country]
    top_jobs = sorted(rows_in_group, key=lambda r: r["salary_usd"], reverse=True)[:TOP_JOB_N]

    print(f"\n[{country}] Top {TOP_JOB_N} salaries:")
    for job in top_jobs:
        print(
            job.get("job_title", "N/A"),
            "| exp:", job.get("experience_level", "N/A"),
            "| remote:", job.get("remote_ratio", "N/A"),
            "| salary_usd:", job.get("salary_usd", "N/A")
        )

# Step 3.6 Remote Ratio
print("\n--- Group 3: Salary by remote_ratio ---")

remote_groups = group_by(clean_rows, "remote_ratio")

remote_stats = []
total_jobs = len(clean_rows)

for rr, rows_in_group in remote_groups.items():
    salaries_r = [r["salary_usd"] for r in rows_in_group]

    remote_stats.append({ 
        "remote_ratio": rr,
        "count": len(salaries_r),
        "sum_salary": sum(salaries_r),
        "share": len(salaries_r) / total_jobs,
        "min_salary": min(salaries_r),
        "max_salary": max(salaries_r),
        "range_salary": max(salaries_r) - min(salaries_r),
        "mean_salary": mean(salaries_r),
        "median_salary": median(salaries_r)
    })

remote_stats_sorted = sorted(remote_stats, key=lambda x: x["remote_ratio"])

print("\nRemote ratio summary (share + salary):")

for item in remote_stats_sorted:
    print(
        "remote_ratio:", item["remote_ratio"],
        "| count:", item["count"],
        "| sum:", item["sum_salary"],                 
        "| share:", round(item["share"] * 100, 2), "%",
        "| min:", item["min_salary"],                   
        "| max:", item["max_salary"],                    
        "| range:", item["range_salary"],                
        "| mean:", round(item["mean_salary"], 2),
        "| median:", item["median_salary"]
    )

## Part 4: Install matplotlib and Python visulazation 
import os
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
print("Script directory:", SCRIPT_DIR)
# Figure 1: Average Salary by Experience Level
print(" Part 4 started")
levels = ["EN", "MI", "SE", "EX"]
mean_by_level = []
median_by_level = []

for lv in levels:
    lv_salaries = [r["salary_usd"] for r in clean_rows if r["experience_level"] == lv]
    mean_by_level.append(mean(lv_salaries))
    median_by_level.append(median(lv_salaries))

plt.figure()
plt.bar(levels, mean_by_level)
plt.title("Average Salary by Experience Level")
plt.xlabel("Experience Level")
plt.ylabel("Mean Salary (USD)")
plt.tight_layout()
plt.savefig("fig1_salary_by_experience.png")
plt.close()
print("Saved: fig1_salary_by_experience.png")

# Figure 2: Remote Work Adoption (Counts)
remote_levels = [0, 50, 100]
remote_counts = [sum(1 for r in clean_rows if r["remote_ratio"] == rr) for rr in remote_levels]

plt.figure()
plt.bar([str(x) for x in remote_levels], remote_counts)
plt.title("Remote Work Adoption (Remote Ratio Distribution)")
plt.xlabel("Remote Ratio (0=Onsite, 50=Hybrid, 100=Remote)")
plt.ylabel("Job Count")
plt.tight_layout()
plt.savefig("fig2_remote_distribution.png")
plt.close()
print("Saved: fig2_remote_distribution.png")

# Figure 3: Mean Salary by Remote Ratio
mean_by_remote = []
for rr in remote_levels:
    rr_salaries = [r["salary_usd"] for r in clean_rows if r["remote_ratio"] == rr]
    mean_by_remote.append(mean(rr_salaries))

plt.figure()
plt.bar([str(x) for x in remote_levels], mean_by_remote)
plt.title("Mean Salary by Remote Ratio")
plt.xlabel("Remote Ratio (0=Onsite, 50=Hybrid, 100=Remote)")
plt.ylabel("Mean Salary (USD)")
plt.tight_layout()
plt.savefig("fig3_salary_by_remote.png")
plt.close()
print("Saved: fig3_salary_by_remote.png")

# Figure 4: Job Postings Over Time (by Month) [datetime]
# Uses posting_date (already parsed into datetime.date in Part 1)
month_counts = Counter()
for row in clean_rows:
    d = row["posting_date"]
    key = (d.year, d.month)   # (YYYY, MM)
    month_counts[key] += 1
months_sorted = sorted(month_counts.keys())
x_labels = [f"{y}-{m:02d}" for (y, m) in months_sorted]
y_counts = [month_counts[k] for k in months_sorted]

plt.figure()
plt.plot(x_labels, y_counts)
plt.xticks(rotation=45, ha="right")
plt.title("AI Job Postings Over Time (by Month)")
plt.xlabel("Posting Month")
plt.ylabel("Job Count")
plt.tight_layout()
plt.savefig("fig4_job_volume_trend.png")
plt.close()
print("Saved: fig4_job_volume_trend.png")

# Figure 5: Top 10 Countries by Average Salary
country_groups = group_by(clean_rows, "company_location")
country_mean_list = []
for country, rows_in_group in country_groups.items():
    salaries_c = [r["salary_usd"] for r in rows_in_group]
    country_mean_list.append((country, mean(salaries_c), len(salaries_c)))
top10_countries = sorted(country_mean_list, key=lambda x: x[1], reverse=True)[:10]
countries = [x[0] for x in top10_countries]
means = [x[1] for x in top10_countries]

plt.figure()
plt.bar(countries, means)
plt.xticks(rotation=45, ha="right")
plt.title("Top 10 Countries by Average Salary")
plt.xlabel("Country")
plt.ylabel("Mean Salary (USD)")
plt.tight_layout()
plt.savefig("fig5_top_countries_avg_salary.png")
plt.close()
print("Saved: fig5_top_countries_avg_salary.png")

#Figure 6: Top 10 Required Skills (Regex + Counter)
print("\nGenerating Top Skills visualization")
skill_counter = Counter()
for row in clean_rows:
    skills_text = row.get("required_skills", "")
#Use regex to extract words and tech title skills
    tokens = re.findall(r"[A-Za-z\+#\.]+", skills_text)
    for token in tokens:
        token = token.lower().strip()
        #Further clean meaningless short conjunctions
        if len(token) > 2:
            skill_counter[token] += 1
top_skills = skill_counter.most_common(10)

skill_names = [item[0] for item in top_skills]
skill_counts = [item[1] for item in top_skills]

plt.figure()
plt.bar(skill_names, skill_counts)
plt.xticks(rotation=45, ha="right")
plt.title("Top 10 Required Skills in AI Job Market")
plt.xlabel("Skill")
plt.ylabel("Frequency")
plt.tight_layout()

out6 = os.path.join(SCRIPT_DIR, "fig6_top_skills.png")
plt.savefig(out6)
plt.close()

print("Saved:", out6)
print(" Part 4 finished ")
## End for my final report data analysis
    