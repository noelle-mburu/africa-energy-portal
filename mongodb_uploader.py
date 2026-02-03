"""
MongoDB Uploader - Phase 4
Uploads transformed data to MongoDB Atlas
"""

import pandas as pd
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class MongoDBUploader:
    """
    Uploads transformed energy data to MongoDB Atlas
    """
    
    def __init__(self):
        """
        Initialize MongoDB connection
        """
        # Load environment variables
        load_dotenv()
        
        self.mongo_uri = os.getenv('MONGO_URI')
        self.db_name = os.getenv('MONGO_DB_NAME')
        self.collection_name = os.getenv('MONGO_COLLECTION')
        
        # Validate environment variables
        if not self.mongo_uri:
            raise ValueError("MONGO_URI not found in .env file")
        if not self.db_name:
            raise ValueError("MONGO_DB_NAME not found in .env file")
        if not self.collection_name:
            raise ValueError("MONGO_COLLECTION not found in .env file")
        
        logger.info("Environment variables loaded successfully")
        logger.info(f"Database: {self.db_name}")
        logger.info(f"Collection: {self.collection_name}")
        
        self.client = None
        self.db = None
        self.collection = None
    
    def connect(self):
        """
        Connect to MongoDB Atlas
        """
        try:
            logger.info("\nConnecting to MongoDB Atlas...")
            self.client = MongoClient(self.mongo_uri)
            
            # Test connection
            self.client.admin.command('ping')
            logger.info("✓ Successfully connected to MongoDB Atlas!")
            
            # Get database and collection
            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]
            
            logger.info(f"✓ Using database: {self.db_name}")
            logger.info(f"✓ Using collection: {self.collection_name}")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ Failed to connect to MongoDB: {str(e)}")
            return False
    
    def prepare_documents(self, csv_file: str) -> list:
        """
        Read CSV and prepare documents for MongoDB
        
        Args:
            csv_file: Path to transformed_data.csv
            
        Returns:
            List of documents ready for MongoDB
        """
        logger.info("\n" + "="*70)
        logger.info("PREPARING DOCUMENTS")
        logger.info("="*70)
        
        logger.info(f"Reading: {csv_file}")
        df = pd.read_csv(csv_file)
        logger.info(f"Loaded {len(df)} rows")
        
        documents = []
        
        for idx, row in df.iterrows():
            # Create document
            doc = {
                'country': row['country'],
                'country_serial': int(row['country_serial']),
                'metric': row['metric'],
                'unit': row['unit'] if pd.notna(row['unit']) else None,
                'sector': row['sector'],
                'sub_sector': row['sub_sector'],
                'sub_sub_sector': row['sub_sub_sector'] if row['sub_sub_sector'] != '' else None,
                'source': row['source'],
                'source_link': row['source_link'],
                'data': {},  # Year data goes here
                'metadata': {
                    'created_at': datetime.now(),
                    'source_files': '69 Excel files from Africa Energy Portal'
                }
            }
            
            # Add year data (2000-2022)
            for year in range(2000, 2023):
                year_col = str(year)
                value = row[year_col]
                
                # Only include non-null values
                if pd.notna(value):
                    doc['data'][str(year)] = float(value)  # Use string key for MongoDB
            
            documents.append(doc)
        
        logger.info(f"✓ Prepared {len(documents)} documents")
        
        # Show sample document
        logger.info("\nSample document structure:")
        logger.info(f"  Country: {documents[0]['country']}")
        logger.info(f"  Metric: {documents[0]['metric']}")
        logger.info(f"  Sector: {documents[0]['sector']}")
        logger.info(f"  Years with data: {len(documents[0]['data'])}")
        logger.info(f"  Sample years: {list(documents[0]['data'].keys())[:5]}")
        
        return documents
    
    def upload_documents(self, documents: list, batch_size: int = 100):
        """
        Upload documents to MongoDB in batches
        
        Args:
            documents: List of documents to upload
            batch_size: Number of documents per batch
        """
        logger.info("\n" + "="*70)
        logger.info("UPLOADING TO MONGODB")
        logger.info("="*70)
        
        # Check if collection already has data
        existing_count = self.collection.count_documents({})
        if existing_count > 0:
            logger.warning(f"\n⚠️  Collection already has {existing_count} documents!")
            response = input("Do you want to (1) Delete and replace or (2) Cancel? [1/2]: ")
            
            if response == '1':
                logger.info("Deleting existing documents...")
                result = self.collection.delete_many({})
                logger.info(f"✓ Deleted {result.deleted_count} documents")
            else:
                logger.info("Upload cancelled")
                return False
        
        total = len(documents)
        logger.info(f"Uploading {total} documents in batches of {batch_size}...")
        
        uploaded = 0
        
        # Upload in batches
        for i in range(0, total, batch_size):
            batch = documents[i:i + batch_size]
            
            try:
                result = self.collection.insert_many(batch)
                uploaded += len(result.inserted_ids)
                logger.info(f"  Progress: {uploaded}/{total} documents uploaded ({(uploaded/total)*100:.1f}%)")
                
            except Exception as e:
                logger.error(f"  ✗ Error uploading batch {i//batch_size + 1}: {str(e)}")
                return False
        
        logger.info(f"\n✓ Successfully uploaded {uploaded} documents!")
        return True
    
    def verify_upload(self):
        """
        Verify the uploaded data
        """
        logger.info("\n" + "="*70)
        logger.info("VERIFYING UPLOAD")
        logger.info("="*70)
        
        # Count documents
        total_docs = self.collection.count_documents({})
        logger.info(f"Total documents in collection: {total_docs}")
        
        # Count by sector
        logger.info("\nDocuments by sector:")
        sectors = self.collection.distinct('sector')
        for sector in sectors:
            count = self.collection.count_documents({'sector': sector})
            logger.info(f"  {sector}: {count} documents")
        
        # Count by country
        countries = self.collection.distinct('country')
        logger.info(f"\nTotal countries: {len(countries)}")
        logger.info(f"  Sample: {', '.join(countries[:5])}")
        
        # Show a sample document
        logger.info("\nSample document from database:")
        sample = self.collection.find_one()
        logger.info(f"  Country: {sample['country']}")
        logger.info(f"  Metric: {sample['metric']}")
        logger.info(f"  Sector: {sample['sector']}")
        logger.info(f"  Years: {list(sample['data'].keys())[:5]}...")
        
        logger.info("\n✓ Verification complete!")
    
    def close(self):
        """
        Close MongoDB connection
        """
        if self.client:
            self.client.close()
            logger.info("\n✓ MongoDB connection closed")
    
    def run(self, csv_file: str):
        """
        Main upload process
        
        Args:
            csv_file: Path to transformed_data.csv
        """
        try:
            # Connect
            if not self.connect():
                return False
            
            # Prepare documents
            documents = self.prepare_documents(csv_file)
            
            # Upload
            success = self.upload_documents(documents)
            
            if success:
                # Verify
                self.verify_upload()
                
                logger.info("\n" + "="*70)
                logger.info("PHASE 4 COMPLETE!")
                logger.info("="*70)
                logger.info(f"✓ {len(documents)} documents uploaded to MongoDB")
                logger.info(f"✓ Database: {self.db_name}")
                logger.info(f"✓ Collection: {self.collection_name}")
                logger.info("\nYou can now view your data in MongoDB Atlas!")
                
            return success
            
        except Exception as e:
            logger.error(f"\n✗ Error during upload: {str(e)}")
            return False
            
        finally:
            self.close()


def main():
    """
    Main function
    """
    print("="*70)
    print("PHASE 4: MONGODB UPLOAD")
    print("="*70)
    print()
    
    CSV_FILE = "transformed_data.csv"
    
    # Check if CSV exists
    if not os.path.exists(CSV_FILE):
        print(f"✗ Error: {CSV_FILE} not found!")
        print("Please run transformer_v4.py first to create the transformed data.")
        return
    
    # Create uploader and run
    uploader = MongoDBUploader()
    success = uploader.run(CSV_FILE)
    
    if success:
        print("\n✓ Phase 4 Complete! Ready for Phase 5 (Validation)")
    else:
        print("\n✗ Upload failed. Please check the errors above.")


if __name__ == "__main__":
    main()