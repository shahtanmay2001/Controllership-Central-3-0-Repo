"""
Sites Data Import

Import site location data from CSV file to database.
"""
from typing import Dict
from app.models.site import Site
from migrations.base import MigrationBase, logger


class SiteMigration(MigrationBase):
    """Handle site data migration"""
    
    def import_sites(self, clear_existing: bool = False) -> Dict:
        """
        Import sites from CSV
        
        Args:
            clear_existing: Whether to clear existing data
            
        Returns:
            Dictionary with import statistics
        """
        session = self.get_session()
        stats = {'inserted': 0, 'errors': 0, 'skipped': 0}
        
        try:
            # Clear existing data if requested
            if clear_existing:
                self.clear_table(session, 'sites')
            
            # Read CSV data
            csv_data = self.read_csv('Sites.csv')
            
            if not csv_data:
                logger.warning("No site data found in CSV")
                return stats
            
            sites = []
            site_names = set()
            
            for idx, row in enumerate(csv_data, 1):
                try:
                    # Extract and clean data
                    site_name = self.clean_string(row.get('Site Name'))
                    region = self.clean_string(row.get('Region'))
                    country = self.clean_string(row.get('Country'))
                    segment = self.clean_string(row.get('Segment'))
                    site_code = self.clean_string(row.get('Site Code'))
                    is_active = self.parse_boolean(row.get('Active', 'true'))
                    
                    # Validate required fields
                    if not site_name:
                        logger.warning(f"Row {idx}: Missing site name, skipping")
                        stats['skipped'] += 1
                        continue
                    
                    # Skip duplicates
                    if site_name in site_names:
                        logger.warning(f"Row {idx}: Duplicate site {site_name}, skipping")
                        stats['skipped'] += 1
                        continue
                    
                    site_names.add(site_name)
                    
                    # Create site object
                    site = Site(
                        site_name=site_name,
                        region=region,
                        country=country,
                        segment=segment,
                        site_code=site_code,
                        is_active=is_active
                    )
                    
                    sites.append(site)
                    
                except Exception as e:
                    logger.error(f"Row {idx}: Failed to process - {e}")
                    stats['errors'] += 1
                    continue
            
            # Batch insert sites
            if sites:
                stats['inserted'] = self.batch_insert(session, sites, batch_size=500)
                logger.info(f"Successfully inserted {stats['inserted']} sites")
            
        except Exception as e:
            logger.error(f"Site migration failed: {e}", exc_info=True)
            stats['errors'] += 1
        finally:
            session.close()
        
        return stats


def run_migration(csv_path: str, db_url: str, clear_existing: bool = False) -> Dict:
    """
    Run site migration
    
    Args:
        csv_path: Path to CSV files directory
        db_url: Database connection URL
        clear_existing: Whether to clear existing data
        
    Returns:
        Dictionary with migration statistics
    """
    migration = SiteMigration(db_url, csv_path)
    return migration.import_sites(clear_existing)
