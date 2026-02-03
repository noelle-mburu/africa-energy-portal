# Africa Energy Portal - Data Pipeline

Automated data extraction and processing pipeline for African energy statistics (2000-2024).

## Project Overview

This project builds a complete data pipeline that:
- Scrapes energy data from the Africa Energy Portal
- Parses and processes 69+ Excel files
- Transforms data into a structured format
- Stores 50,000+ data points in MongoDB Atlas
- Validates data quality (97-99% completeness)

## Data Coverage

- **Countries:** 54 African nations
- **Time Period:** 2000-2024
- **Categories:**
  - Electricity
  - Energy
  - Social and Economic
- **Data Points:** 50,000+
- **Completeness:** 97-99% across all sectors

## Tech Stack

- **Python 3.x**
- **Selenium** - Web scraping & automation
- **Pandas** - Data parsing & transformation
- **MongoDB Atlas** - Cloud database storage
- **Python-dotenv** - Environment variable management

## Project Structure
```
├── scraper.py           # Web scraping module
├── parser.py            # Excel file parser
├── transformer.py       # Data transformation
├── mongodb_uploader.py  # Database operations
├── validator.py         # Data validation
├── config.py            # Configuration settings
├── requirements.txt     # Python dependencies
└── validation_report.txt # Data quality report
```

## Installation

### Prerequisites
- Python 3.8+
- Chrome browser
- MongoDB Atlas account

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/noelle-mburu/africa-energy-portal.git
cd africa-energy-portal
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**

Create a `.env` file:
```
MONGODB_URI=your_mongodb_connection_string
DATABASE_NAME=your_database_name
```

## Usage

### Run Complete Pipeline
```bash
# 1. Scrape data from Africa Energy Portal
python scraper.py

# 2. Parse downloaded Excel files
python parser.py

# 3. Transform data
python transformer.py

# 4. Upload to MongoDB
python mongodb_uploader.py

# 5. Validate data quality
python validator.py
```

### Individual Modules

**Scraping only:**
```bash
python scraper.py
```

**Upload existing data:**
```bash
python mongodb_uploader.py
```

## Results

- ✅ Successfully scraped 69 Excel files
- ✅ Processed 50,000+ data points
- ✅ Achieved 97-99% data completeness
- ✅ Validated data quality across all sectors
- ✅ Deployed to MongoDB Atlas cloud database

## Data Validation

The project includes comprehensive validation:
- Missing value detection
- Data type verification
- Completeness metrics per country/sector
- Automated validation reporting

See `validation_report.txt` for detailed results.

## Pipeline Phases

### Phase 1: Web Scraping
- Automated browser navigation with Selenium
- Dynamic content handling
- Excel file downloads for 23+ countries

### Phase 2: Data Parsing
- Excel file processing with Pandas
- Memory-efficient chunking
- Data type optimization

### Phase 3: Transformation
- Data structure standardization
- Country/indicator normalization
- Time series formatting

### Phase 4: Database Storage
- MongoDB Atlas integration
- Secure credential management
- Efficient bulk operations

### Phase 5: Validation
- Data quality checks
- Completeness analysis
- Automated reporting

## Security

- Environment variables for sensitive data
- `.gitignore` configured to exclude credentials
- MongoDB connection string encryption

## Challenges Solved

- **JavaScript-rendered content:** Used Selenium instead of requests/BeautifulSoup
- **Memory constraints:** Implemented chunked processing for large datasets
- **Data consistency:** Built validation framework
- **MongoDB schema design:** Avoided mutable default parameters

## Future Improvements

- Add data visualization dashboard
- Implement automated scheduling
- Add API for data access
- Create interactive Streamlit app

## Contributing

This is a portfolio project, but suggestions and feedback are welcome!

## Contact

**Noelle Mburu**
- GitHub: [@noelle-mburu](https://github.com/noelle-mburu)
- LinkedIn: www.linkedin.com/in/noelle-mburu
- Email: noellemburu@gmail.com

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Africa Energy Portal for providing the data
- MongoDB Atlas for cloud database hosting

---

**Built with ❤️ for data-driven insights into African energy development**
```