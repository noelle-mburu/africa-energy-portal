"""
Excel Parser Module for Africa Energy Portal Data
Reads all downloaded Excel files and extracts data into a unified format
"""

import pandas as pd
from pathlib import Path
import logging

# Set up logging to track progress
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class ExcelParser:
    """
    Parses Excel files from Africa Energy Portal downloads
    
    Purpose: Read all 69 Excel files and combine them into one dataset
    """
    
    def __init__(self, downloads_dir: str):
        """
        Initialize the parser
        
        Args:
            downloads_dir: Full path to folder with Excel files
                          (e.g., "D:\\LuxDev\\Internship Project\\downloads")
        """
        self.downloads_dir = Path(downloads_dir)
        self.all_data = []  # Will store all extracted data
        
        # Validate that the directory exists
        if not self.downloads_dir.exists():
            raise FileNotFoundError(f"Directory not found: {downloads_dir}")
    
    def parse_filename(self, filename: str) -> tuple:
        """
        Extract category and year from filename
        
        Examples:
            "Database_Electricity_2000.xlsx" → ("Electricity", 2000)
            "Database_Energy_2015.xlsx" → ("Energy", 2015)
            "Database_Social_Economic_2020.xlsx" → ("Social_Economic", 2020)
        
        Args:
            filename: Name of the Excel file
            
        Returns:
            tuple: (category, year)
        """
        # Remove .xlsx extension
        name = filename.replace('.xlsx', '')
        
        # Split by underscores: ['Database', 'Electricity', '2000']
        parts = name.split('_')
        
        # Last part is always the year
        year = int(parts[-1])
        
        # Everything between 'Database' and year is the category
        # For "Database_Social_Economic_2000" → parts[1:-1] = ['Social', 'Economic']
        category_parts = parts[1:-1]
        category = '_'.join(category_parts)
        
        return category, year
    
    def parse_single_file(self, filepath: Path) -> pd.DataFrame:
        """
        Parse one Excel file and return its data
        
        Args:
            filepath: Path to the Excel file
            
        Returns:
            DataFrame with columns: country, indicator, year, value, category
        """
        logger.info(f"Parsing: {filepath.name}")
        
        try:
            # Extract category and year from filename
            category, year = self.parse_filename(filepath.name)
            
            # Read Excel file
            # We know all files have 3 columns: Country | Indicator | [Year]
            df = pd.read_excel(filepath)
            
            # The year column has the year as its header (e.g., "2000")
            # Get the name of the third column (the year column)
            year_column = df.columns[2]
            
            # Rename columns to standard names
            df.columns = ['country', 'indicator', 'value']
            
            # Add metadata columns
            df['year'] = year  # The year this data represents
            df['category'] = category  # Electricity, Energy, or Social_Economic
            
            # Reorder columns for clarity
            df = df[['country', 'indicator', 'year', 'value', 'category']]
            
            logger.info(f"  ✓ Extracted {len(df)} rows from {category} {year}")
            
            return df
            
        except Exception as e:
            logger.error(f"  ✗ Error parsing {filepath.name}: {str(e)}")
            return pd.DataFrame()  # Return empty DataFrame on error
    
    def parse_all_files(self) -> pd.DataFrame:
        """
        Parse all Excel files in the downloads directory
        
        Returns:
            Combined DataFrame with all data from all 69 files
        """
        logger.info("=" * 70)
        logger.info("STARTING EXCEL PARSING")
        logger.info("=" * 70)
        
        # Find all Excel files in the directory
        excel_files = list(self.downloads_dir.glob("Database_*.xlsx"))
        
        if not excel_files:
            raise FileNotFoundError(f"No Excel files found in {self.downloads_dir}")
        
        logger.info(f"Found {len(excel_files)} Excel files")
        logger.info("")
        
        all_dataframes = []
        
        # Parse each file
        for filepath in sorted(excel_files):
            df = self.parse_single_file(filepath)
            
            if not df.empty:
                all_dataframes.append(df)
        
        # Combine all dataframes into one
        logger.info("")
        logger.info("=" * 70)
        logger.info("COMBINING ALL DATA")
        logger.info("=" * 70)
        
        combined_df = pd.concat(all_dataframes, ignore_index=True)
        
        logger.info(f"Total rows extracted: {len(combined_df):,}")
        logger.info(f"Unique countries: {combined_df['country'].nunique()}")
        logger.info(f"Unique indicators: {combined_df['indicator'].nunique()}")
        logger.info(f"Year range: {combined_df['year'].min()} - {combined_df['year'].max()}")
        logger.info(f"Categories: {', '.join(combined_df['category'].unique())}")
        
        return combined_df
    
    def save_parsed_data(self, output_file: str):
        """
        Parse all files and save combined data to CSV
        
        Args:
            output_file: Path where to save the CSV file
        """
        df = self.parse_all_files()
        df.to_csv(output_file, index=False)
        logger.info("")
        logger.info(f"✓ Saved parsed data to: {output_file}")
        return df


def main():
    """
    Main function to run the parser
    Usage: python parser.py
    """
    # UPDATE THIS PATH to your downloads folder
    DOWNLOADS_DIR = r"D:\LuxDev\Internship Project\downloads"
    OUTPUT_FILE = "parsed_data.csv"
    
    # Create parser and run
    parser = ExcelParser(DOWNLOADS_DIR)
    df = parser.save_parsed_data(OUTPUT_FILE)
    
    # Show sample of the data
    print("\n" + "=" * 70)
    print("SAMPLE OF PARSED DATA (First 10 rows)")
    print("=" * 70)
    print(df.head(10).to_string(index=False))
    
    print("\n" + "=" * 70)
    print("DATA SUMMARY BY CATEGORY")
    print("=" * 70)
    summary = df.groupby('category').agg({
        'country': 'nunique',
        'indicator': 'nunique',
        'year': ['min', 'max', 'nunique']
    })
    print(summary)
    
    print("\n✓ Phase 2 Complete! Ready for Phase 3 (Data Transformation)")


if __name__ == "__main__":
    main()