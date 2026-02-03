"""
Data Transformer Module for Africa Energy Portal Data
VERSION 4 - Fixed memory issue by using groupby instead of pivot_table
"""

import pandas as pd
import re
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class DataTransformer:
    """
    Transforms parsed data into MongoDB schema format
    
    Target schema:
    ["country", "country_serial", "metric", "unit", "sector", 
     "sub_sector", "sub_sub_sector", "source_link", "source", 
     "2000", "2001", ..., "2022"]
    """
    
    def __init__(self, parsed_data_file: str):
        """
        Initialize transformer
        
        Args:
            parsed_data_file: Path to parsed_data.csv
        """
        logger.info(f"Loading data from: {parsed_data_file}")
        self.df = pd.read_csv(parsed_data_file)
        logger.info(f"Loaded {len(self.df)} rows")
        
        # Show initial category distribution
        logger.info("\nINITIAL CATEGORY DISTRIBUTION:")
        cat_counts = self.df['category'].value_counts()
        for cat, count in cat_counts.items():
            logger.info(f"  {cat}: {count} rows")
        
        self.source = "Africa Energy Portal"
        self.source_link = "https://africa-energy-portal.org/database"
        
        # Sub-sector keywords for classification
        self.subsector_keywords = {
            'Access': ['access'],
            'Supply': ['export', 'import', 'supply', 'production', 'generation capacity', 'net imports'],
            'Technical': ['consumption', 'final consumption', 'generated', 'losses', 'installed'],
            'Efficiency': ['efficiency', 'intensity'],
            'National Account': ['gdp', 'gross domestic', 'economic', 'expenditure'],
            'Population': ['population']
        }
        
    def assign_country_serials(self) -> dict:
        """
        Create alphabetical mapping of countries to serial numbers
        
        Returns:
            dict: {country_name: serial_number}
        """
        logger.info("\n" + "="*70)
        logger.info("STEP 1: Assigning country serial numbers...")
        logger.info("="*70)
        
        # Get unique countries and sort alphabetically
        countries = sorted(self.df['country'].unique())
        
        # Create mapping: Algeria=1, Angola=2, etc.
        country_serial_map = {country: idx + 1 for idx, country in enumerate(countries)}
        
        logger.info(f"✓ Assigned serials to {len(countries)} countries")
        logger.info(f"  Sample: Algeria={country_serial_map.get('Algeria')}, "
                   f"Kenya={country_serial_map.get('Kenya')}, "
                   f"Zimbabwe={country_serial_map.get('Zimbabwe')}")
        
        return country_serial_map
    
    def parse_indicator(self, indicator: str) -> dict:
        """
        Parse indicator string to extract metric, unit, and sub_sub_sector
        
        Only National, Rural, Urban are treated as sub_sub_sector.
        Everything else stays in the metric name.
        
        Args:
            indicator: Full indicator string
            
        Returns:
            dict with keys: metric, unit, sub_sub_sector
        """
        # Extract unit (text in parentheses at the end)
        unit_match = re.search(r'\(([^)]+)\)$', indicator)
        unit = unit_match.group(1) if unit_match else None
        
        # Remove unit from indicator to get the metric part
        metric_part = re.sub(r'\s*\([^)]+\)$', '', indicator)
        
        # Valid geographic sub_sub_sectors (only these should be split out)
        valid_geographic = ['National', 'Rural', 'Urban']
        
        # Check if there's a hyphen and what comes after it
        if '-' in metric_part:
            parts = metric_part.rsplit('-', 1)  # Split from right, max 1 split
            last_part = parts[1].strip()
            
            # Only separate if the last part is a valid geographic breakdown
            if last_part in valid_geographic:
                metric = parts[0].strip()
                sub_sub_sector = last_part
            else:
                # Keep the whole thing as metric (e.g., "Non-renewable energy")
                metric = metric_part.strip()
                sub_sub_sector = None
        else:
            metric = metric_part.strip()
            sub_sub_sector = None
        
        return {
            'metric': metric,
            'unit': unit,
            'sub_sub_sector': sub_sub_sector
        }
    
    def classify_subsector(self, indicator: str, category: str) -> str:
        """
        Classify indicator into sub_sector based on keywords
        
        Args:
            indicator: Full indicator string (lowercase for matching)
            category: Electricity, Energy, or Social_Economic
            
        Returns:
            Sub-sector name or "Other"
        """
        indicator_lower = indicator.lower()
        
        # Check each subsector's keywords
        for subsector, keywords in self.subsector_keywords.items():
            for keyword in keywords:
                if keyword in indicator_lower:
                    return subsector
        
        # If no match, return "Other"
        return "Other"
    
    def transform_data(self) -> pd.DataFrame:
        """
        Main transformation function - using groupby instead of pivot_table
        
        Returns:
            DataFrame in MongoDB schema format
        """
        logger.info("\n" + "="*70)
        logger.info("STARTING DATA TRANSFORMATION")
        logger.info("="*70)
        
        # Step 1: Assign country serials
        country_serial_map = self.assign_country_serials()
        self.df['country_serial'] = self.df['country'].map(country_serial_map)
        
        # Step 2: Parse indicators
        logger.info("\n" + "="*70)
        logger.info("STEP 2: Parsing indicators...")
        logger.info("="*70)
        
        parsed = self.df['indicator'].apply(self.parse_indicator)
        self.df['metric'] = parsed.apply(lambda x: x['metric'])
        self.df['unit'] = parsed.apply(lambda x: x['unit'])
        self.df['sub_sub_sector'] = parsed.apply(lambda x: x['sub_sub_sector'])
        
        logger.info(f"✓ Extracted metrics and units")
        logger.info(f"  With geographic breakdown (National/Rural/Urban): {self.df['sub_sub_sector'].notna().sum()}")
        logger.info(f"  Without geographic breakdown (null): {self.df['sub_sub_sector'].isna().sum()}")
        
        # Step 3: Classify sub_sectors
        logger.info("\n" + "="*70)
        logger.info("STEP 3: Classifying sub-sectors...")
        logger.info("="*70)
        
        self.df['sub_sector'] = self.df.apply(
            lambda row: self.classify_subsector(row['indicator'], row['category']), 
            axis=1
        )
        
        subsector_counts = self.df['sub_sector'].value_counts()
        logger.info(f"✓ Sub-sector distribution (before pivot):")
        for subsector, count in subsector_counts.items():
            logger.info(f"    {subsector}: {count} rows")
        
        # Step 4: Rename category to sector
        logger.info("\n" + "="*70)
        logger.info("STEP 4: Setting sector names...")
        logger.info("="*70)
        
        self.df['sector'] = self.df['category'].replace({
            'Social_Economic': 'Social and Economic'
        })
        
        sector_counts = self.df['sector'].value_counts()
        logger.info(f"✓ Sector distribution (before transformation):")
        for sector, count in sector_counts.items():
            logger.info(f"    {sector}: {count} rows")
        
        # Step 5: Add metadata
        logger.info("\n" + "="*70)
        logger.info("STEP 5: Adding metadata...")
        logger.info("="*70)
        
        self.df['source'] = self.source
        self.df['source_link'] = self.source_link
        logger.info(f"✓ Added source information to all rows")
        
        # Step 6: Transform using groupby (FIXED - no more pivot_table!)
        logger.info("\n" + "="*70)
        logger.info("STEP 6: Transforming data (converting years to columns)...")
        logger.info("="*70)
        
        logger.info(f"Rows before transformation: {len(self.df)}")
        
        # Fill nulls with empty string for sub_sub_sector
        self.df['sub_sub_sector'] = self.df['sub_sub_sector'].fillna('')
        
        # Group by all metadata columns and collect year values
        group_cols = ['country', 'country_serial', 'metric', 'unit', 'sector', 
                      'sub_sector', 'sub_sub_sector', 'source_link', 'source']
        
        logger.info("Grouping data by metadata columns...")
        
        # Create a dictionary to store year values for each group
        result_rows = []
        
        grouped = self.df.groupby(group_cols)
        logger.info(f"Found {len(grouped)} unique country-metric combinations")
        
        # Process each group
        for group_keys, group_data in grouped:
            # Create a row with metadata
            row_dict = dict(zip(group_cols, group_keys))
            
            # Add year values
            for _, data_row in group_data.iterrows():
                year_col = str(int(data_row['year']))
                row_dict[year_col] = data_row['value']
            
            result_rows.append(row_dict)
        
        # Convert to DataFrame
        result_df = pd.DataFrame(result_rows)
        
        logger.info(f"✓ Transformed to {len(result_df)} unique country-metric combinations")
        
        # Show final sector distribution
        logger.info("\n✓ Final sector distribution:")
        final_sector_counts = result_df['sector'].value_counts()
        for sector, count in final_sector_counts.items():
            logger.info(f"    {sector}: {count} unique country-metric combinations")
        
        # Step 7: Ensure all years 2000-2022 are present
        logger.info("\n" + "="*70)
        logger.info("STEP 7: Ensuring all year columns exist...")
        logger.info("="*70)
        
        year_columns = [str(year) for year in range(2000, 2023)]
        for year in year_columns:
            if year not in result_df.columns:
                result_df[year] = None
                logger.info(f"  Added missing year column: {year}")
        
        # Step 8: Reorder columns to match schema
        metadata_cols = ['country', 'country_serial', 'metric', 'unit', 'sector', 
                        'sub_sector', 'sub_sub_sector', 'source_link', 'source']
        final_columns = metadata_cols + year_columns
        result_df = result_df[final_columns]
        
        logger.info("\n" + "="*70)
        logger.info("TRANSFORMATION SUMMARY")
        logger.info("="*70)
        logger.info(f"Total rows (country-metric combinations): {len(result_df)}")
        logger.info(f"Total columns: {len(result_df.columns)}")
        logger.info(f"  Metadata columns: 9")
        logger.info(f"  Year columns: 23 (2000-2022)")
        logger.info(f"Countries: {result_df['country'].nunique()}")
        logger.info(f"Unique metrics: {result_df['metric'].nunique()}")
        logger.info(f"Sectors: {', '.join(sorted(result_df['sector'].unique()))}")
        
        return result_df
    
    def generate_report(self, transformed_df: pd.DataFrame) -> dict:
        """
        Generate quality report on transformed data
        
        Args:
            transformed_df: Transformed DataFrame
            
        Returns:
            dict with report statistics
        """
        logger.info("\n" + "="*70)
        logger.info("DATA QUALITY REPORT")
        logger.info("="*70)
        
        report = {}
        
        # 1. Null sub_sub_sectors
        # Note: We replaced nulls with empty strings
        null_subsub = transformed_df[transformed_df['sub_sub_sector'] == '']
        report['null_sub_sub_sector_count'] = len(null_subsub)
        report['null_sub_sub_sector_pct'] = (len(null_subsub) / len(transformed_df)) * 100
        
        logger.info(f"\n1. SUB_SUB_SECTORS (Geographic Breakdown):")
        logger.info(f"   With breakdown (National/Rural/Urban): {(transformed_df['sub_sub_sector'] != '').sum()}")
        logger.info(f"   Without breakdown (empty): {report['null_sub_sub_sector_count']} ({report['null_sub_sub_sector_pct']:.1f}%)")
        
        if report['null_sub_sub_sector_count'] > 0:
            logger.info(f"\n   Sample metrics without geographic breakdown:")
            for metric in null_subsub['metric'].unique()[:5]:
                logger.info(f"     - {metric}")
        
        # 2. Data completeness by sector
        logger.info(f"\n2. DATA COMPLETENESS BY SECTOR:")
        year_cols = [str(year) for year in range(2000, 2023)]
        
        for sector in sorted(transformed_df['sector'].unique()):
            sector_df = transformed_df[transformed_df['sector'] == sector]
            total_cells = len(sector_df) * len(year_cols)
            filled_cells = sector_df[year_cols].notna().sum().sum()
            pct = (filled_cells / total_cells) * 100
            logger.info(f"   {sector}: {filled_cells}/{total_cells} cells filled ({pct:.1f}%)")
        
        # 3. Sub-sector distribution
        logger.info(f"\n3. SUB-SECTOR CLASSIFICATION:")
        subsector_dist = transformed_df.groupby(['sector', 'sub_sector']).size()
        for (sector, subsector), count in subsector_dist.items():
            logger.info(f"   {sector} → {subsector}: {count}")
        
        report['subsector_distribution'] = subsector_dist.to_dict()
        
        logger.info("\n" + "="*70)
        
        return report
    
    def save_transformed_data(self, output_file: str):
        """
        Transform data and save to CSV
        
        Args:
            output_file: Path for output CSV
        """
        # Transform
        transformed_df = self.transform_data()
        
        # Generate report
        report = self.generate_report(transformed_df)
        
        # Save
        transformed_df.to_csv(output_file, index=False)
        logger.info(f"\n✓ Saved transformed data to: {output_file}")
        logger.info(f"✓ Ready for MongoDB upload (Phase 4)")
        
        return transformed_df, report


def main():
    """
    Main function to run the transformer
    Usage: python transformer_v4.py
    """
    INPUT_FILE = "parsed_data.csv"
    OUTPUT_FILE = "transformed_data.csv"
    
    print("="*70)
    print("DATA TRANSFORMER V4 - Fixed Memory Issue")
    print("="*70)
    print(f"Input: {INPUT_FILE}")
    print(f"Output: {OUTPUT_FILE}\n")
    
    # Create transformer and run
    transformer = DataTransformer(INPUT_FILE)
    df, report = transformer.save_transformed_data(OUTPUT_FILE)
    
    # Show sample
    print("\n" + "="*70)
    print("SAMPLE OF TRANSFORMED DATA (First 5 rows, selected columns)")
    print("="*70)
    
    display_cols = ['country', 'sector', 'metric', 'unit', 'sub_sector', 'sub_sub_sector', '2000', '2010', '2022']
    print(df[display_cols].head(5).to_string(index=False))
    
    print("\n✓ Phase 3 Complete! Ready for Phase 4 (MongoDB Upload)")


if __name__ == "__main__":
    main()