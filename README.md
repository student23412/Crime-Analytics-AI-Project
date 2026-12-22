# Metropolitan Crime Analytics

A Python desktop application for exploring, comparing and analysing recorded crime statistics across metropolitan cities and years. The project combines interactive charts, searchable data exploration, city-year analytical reports and an explainable action-planning module that turns observed data patterns into public-safety and policy options.

> **Important:** This application is a data-analysis and decision-support project. Its outputs describe the data supplied to it; they are not predictions, proof of causation, official police instructions or legal advice.

## Features

### 1. Dashboard
- View an overview of the loaded crime dataset.
- Filter the dashboard by year, city and crime category.
- See headline metrics such as total recorded cases, number of cities, years and categories.
- View a ranking-style chart of metropolitan cities by recorded cases for the selected filters.

### 2. Compare Cities
- Select two cities and compare their recorded case totals.
- Compare totals for a selected year or view the year-by-year trend across the available dataset.
- View the absolute difference between the two selected cities.

### 3. Crime Trends
- Select a city and view its recorded cases over time.
- Explore how the total changes across the years available in the CSV.

### 4. Crime Categories
- Explore the cities with the highest recorded totals for a selected crime category.
- Filter the category view by year.
- The application uses categories present in the loaded dataset rather than assuming every category exists in every city or year.

### 5. City Rankings
- Rank the cities in the dataset by recorded cases for a selected year.
- View the comparison as a horizontal bar chart.

### 6. Data Explorer
- Search the loaded dataset across its fields.
- Inspect records in a sortable-style table view with vertical and horizontal scrolling.
- The table displays up to the first 1,000 matching records at a time.

### 7. City-Year Reports
Generate an analytical report for a selected city and year. Each report includes:
- **Executive summary:** total recorded cases and comparison with the previous calendar year, when available.
- **Historical comparison:** comparison with the average of up to the three most recent earlier years available for that city.
- **Category profile:** the five categories with the largest recorded totals and their share of the selected year's total.
- **Largest category movements:** the five largest absolute category-count changes compared with the previous calendar year, when comparable data exists.
- **Data coverage:** categories and years represented in the dataset for the selected city.
- **Methodology and limitations:** an explanation of how the figures were calculated and what they do not establish.
- **Export:** save the generated report as a plain-text `.txt` file.

Duplicate rows for a city, year and category are aggregated before category totals and shares are calculated. Percentage changes are not calculated when the comparison baseline is missing or zero.

### 8. AI Action Planner (explainable, data-driven recommendation engine)
The Action Planner analyses a selected city's data for a selected year and generates a structured action plan. It considers:
- Crime-category concentration (categories with higher recorded totals and their share of the selected year's total).
- Year-on-year category movement, where a previous-year comparison is available.
- Overall recorded-case movement compared with the previous calendar year.

Based on these signals, the planner proposes tailored options such as:
- Police, civic and community prevention measures.
- Public awareness, reporting-access and victim-support improvements.
- Potential regulatory or policy areas for qualified authorities to review.
- Success measures for evaluating a proposed intervention.
- An implementation roadmap: immediate (0–30 days), near term (1–3 months) and review (3–6 months).

The recommendations are generated locally through transparent Python rules and the patterns in the supplied dataset. **The current implementation does not call an external generative-AI service, train a machine-learning model, browse current legislation or independently verify policies.** It is therefore more accurately described as an explainable, data-driven recommendation engine than an autonomous AI system. The action plan can be exported as a `.txt` file.

### 9. Add Crime Data
- Import additional CSV files through the application.
- Check that required columns are present before importing.
- Merge valid records into the application's dataset workflow.
- The app does not fabricate missing crime figures.

### 10. About & Sources
- View project information, dataset coverage and data limitations.
- The interface identifies the National Crime Records Bureau (NCRB), Ministry of Home Affairs, Government of India, and the Open Government Data Platform as intended official data-source references.

## Technology Stack

- **Python** — application logic
- **Tkinter / ttk** — desktop graphical user interface
- **Pandas** — CSV loading, cleaning, grouping and statistical calculations
- **Matplotlib** — charts and visualisations

## Requirements

- Python 3.9 or later is recommended.
- `pandas`
- `matplotlib`
- Tkinter (usually included with standard Python installations; on some Linux distributions it may need to be installed separately).

Install the Python packages:

```bash
python -m pip install pandas matplotlib
```

## Project Setup

1. Download or clone this repository.
2. Place the application Python file and `crime_data.csv` in the same folder.
3. Install the required packages.
4. Run the application:

```bash
python Metropolitan_Crime_Analytics_Reports.py
```

The app looks for `crime_data.csv` in the same directory as the Python script. If the file is missing or has an invalid format, the application displays a data error.

## Dataset Format

The CSV file must contain these four columns (spelling and capitalisation matter):

| Column | Description | Example |
|---|---|---|
| `City` | Metropolitan city name | `Delhi` |
| `Year` | Year of the record | `2023` |
| `Crime_Category` | Crime category label | `Theft` |
| `Cases` | Number of recorded cases | `1250` |

Example CSV:

```csv
City,Year,Crime_Category,Cases
Delhi,2022,Theft,1100
Delhi,2023,Theft,1250
Mumbai,2022,Cyber Crime,420
Mumbai,2023,Cyber Crime,510
```

This is only an example of the required format, not a claim about actual crime statistics. Use verified, appropriately documented data for any real analysis. Keep source, publication year, definitions and any transformations documented alongside the dataset.

## How the Analysis Works

### Descriptive analysis
- Records are filtered by city, year and category as required by each page.
- Case totals are calculated by summing the `Cases` field.
- Category totals are grouped by `Crime_Category`.
- Category shares are calculated as a category's cases divided by the selected city-year total.
- Year-on-year percentage change is calculated as:

  `((current year total - previous year total) / previous year total) * 100`

- Historical comparisons use up to the three most recent earlier years actually present for that city.

### Action planning
The planner uses the observed category names, recorded totals, category shares and available year-on-year changes to select relevant recommendation templates. A marked increase can trigger a recommendation to validate the data and consider an evaluated prevention pilot. Recommendations are deduplicated and presented with potential police/civic measures, policy options, success measures and a staged review plan.

## Data Quality, Responsible Use and Limitations

Please read these points before interpreting the results:

- **Recorded cases are not the same as actual crime incidence.** Changes may reflect reporting behaviour, registration practices, policing, legal definitions or data collection changes.
- **Counts are not population-adjusted rates.** The current analysis does not calculate crime per capita because population denominators are not part of the required dataset schema.
- **Coverage may be incomplete.** A missing city-year-category row is not proof that zero incidents occurred.
- **Comparisons require consistent definitions.** Check that categories and collection methods are comparable across cities and years.
- **Do not infer causation.** A rise or fall in recorded cases does not by itself explain why it happened.
- **Recommendations require human review.** Local authorities, subject-matter experts and affected communities should validate context and feasibility before considering action.
- **No profiling or automatic enforcement.** Aggregate statistics should not be used to label individuals or communities, or by themselves justify stops, surveillance, arrests or restrictions.
- **Regulatory proposals need due process.** Any proposed regulation requires legal and constitutional review, public consultation, proportionality, privacy protections and independent oversight.
- **Evaluate interventions.** Use baselines, transparent outcome measures and follow-up reviews; revise or stop measures that do not work.

## Suggested Repository Structure

```text
Metropolitan-Crime-Analytics/
├── Metropolitan_Crime_Analytics_Reports.py
├── crime_data.csv
├── README.md
└── requirements.txt   # optional: list pandas and matplotlib here
```

A minimal `requirements.txt` can contain:

```text
pandas
matplotlib
```

## Future Improvements

Possible extensions include:
- Population-adjusted rates when reliable population data is available.
- Data-source metadata and validation reports for each imported file.
- Better handling of category-definition changes across years.
- Exporting reports to PDF or Excel.
- Optional integration with a verified generative-AI service for narrative drafting, with clear source citations and human review.
- Evaluation dashboards to track whether proposed prevention programmes achieve measurable outcomes.

## Project Purpose

Metropolitan Crime Analytics is designed to make crime statistics easier to explore and interpret. By combining city comparisons, trend visualisation, city-year reports and a transparent action-planning workflow, the project demonstrates how data analysis can support evidence-informed discussion about public safety and policy.

---

**Data note:** The application reads the local `crime_data.csv` supplied by the user. The Python code does not itself guarantee that the file contains complete, current or official NCRB data. Verify the dataset's provenance before publishing results or using them for decisions.
