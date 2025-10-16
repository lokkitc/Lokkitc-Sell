"""
Database backup script
Run this script to create a backup of the database
"""
import asyncio
import sys
import os
from pathlib import Path
from datetime import datetime
import subprocess

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.config import settings


async def backup_database():
    """Create database backup"""
    print("🚀 Starting database backup...")
    
    # Create backups directory
    backup_dir = Path("backups")
    backup_dir.mkdir(exist_ok=True)
    
    # Generate backup filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"lokkitc_sell_backup_{timestamp}.sql"
    backup_path = backup_dir / backup_filename
    
    try:
        # Create backup using pg_dump
        # Note: This requires pg_dump to be installed and in PATH
        cmd = [
            "pg_dump",
            "-h", settings.DATABASE_HOST,
            "-p", str(settings.DATABASE_PORT),
            "-U", settings.DATABASE_USER,
            "-d", settings.DATABASE_NAME,
            "-f", str(backup_path)
        ]
        
        # Set environment variable for password
        env = os.environ.copy()
        env["PGPASSWORD"] = settings.DATABASE_PASSWORD
        
        print(f"Creating backup: {backup_path}")
        result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ Database backup created successfully: {backup_path}")
            print(f"Backup size: {backup_path.stat().st_size / 1024 / 1024:.2f} MB")
        else:
            print(f"❌ Backup failed: {result.stderr}")
            return False
            
    except FileNotFoundError:
        print("⚠️  pg_dump not found. Please install PostgreSQL client tools.")
        print("Backup not created.")
        return False
    except Exception as e:
        print(f"❌ Backup failed: {str(e)}")
        return False
    
    return True


async def list_backups():
    """List all available backups"""
    backup_dir = Path("backups")
    if not backup_dir.exists():
        print("No backups directory found.")
        return
    
    backups = list(backup_dir.glob("*.sql"))
    if not backups:
        print("No backups found.")
        return
    
    print("📊 Available backups:")
    for backup in sorted(backups, reverse=True):
        size_mb = backup.stat().st_size / 1024 / 1024
        mtime = datetime.fromtimestamp(backup.stat().st_mtime)
        print(f"  {backup.name} ({size_mb:.2f} MB) - {mtime.strftime('%Y-%m-%d %H:%M:%S')}")


async def restore_database(backup_file: str):
    """Restore database from backup"""
    backup_path = Path("backups") / backup_file
    
    if not backup_path.exists():
        print(f"❌ Backup file not found: {backup_path}")
        return False
    
    try:
        # Restore using psql
        # Note: This will overwrite the current database!
        cmd = [
            "psql",
            "-h", settings.DATABASE_HOST,
            "-p", str(settings.DATABASE_PORT),
            "-U", settings.DATABASE_USER,
            "-d", settings.DATABASE_NAME,
            "-f", str(backup_path)
        ]
        
        # Set environment variable for password
        env = os.environ.copy()
        env["PGPASSWORD"] = settings.DATABASE_PASSWORD
        
        print(f"⚠️  Restoring database from: {backup_path}")
        print("This will overwrite the current database. Are you sure? (y/N)")
        
        # In a real script, you'd want to confirm here
        # For now, we'll just show the warning
        
        print("Restoration functionality is not fully implemented in this script.")
        print("Please use 'psql' command directly for restoration:")
        print(f"  psql -h {settings.DATABASE_HOST} -p {settings.DATABASE_PORT} -U {settings.DATABASE_USER} -d {settings.DATABASE_NAME} -f {backup_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Restore failed: {str(e)}")
        return False


async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Database backup and restore tool")
    parser.add_argument("action", choices=["backup", "list", "restore"], 
                       help="Action to perform")
    parser.add_argument("--file", help="Backup file to restore")
    
    args = parser.parse_args()
    
    if args.action == "backup":
        await backup_database()
    elif args.action == "list":
        await list_backups()
    elif args.action == "restore":
        if not args.file:
            print("❌ Please specify a backup file to restore using --file")
            return
        await restore_database(args.file)


if __name__ == "__main__":
    asyncio.run(main())
