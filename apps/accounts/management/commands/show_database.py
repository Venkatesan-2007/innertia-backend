"""
Django management command to display database tables and their structure
Usage: python manage.py show_database
"""

from django.core.management.base import BaseCommand
from django.db import connection
import sqlite3
from colorama import Fore, Back, Style, init

# Initialize colorama for colored output
init(autoreset=True)


class Command(BaseCommand):
    help = "Display database tables with their structure and sample data"

    def handle(self, *args, **options):
        """
        Main handler - displays complete database information
        """
        db_path = 'db.sqlite3'
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Header
        self.stdout.write("\n" + "=" * 130)
        self.stdout.write(
            Back.CYAN + Fore.BLACK +
            "INNERTIA DATABASE SCHEMA & TABLES".center(130) +
            Style.RESET_ALL
        )
        self.stdout.write("=" * 130 + "\n")

        # Get all table names
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        )
        tables = cursor.fetchall()

        # Dictionary to categorize tables
        table_groups = {
            'Accounts & Users': [],
            'Content Management': [],
            'Exam Sessions': [],
            'AI & Doubts': [],
            'Notes & Syncing': [],
            'Attendance & Violations': [],
            'Analytics': [],
            'Django Core': []
        }

        # Categorize tables
        for table in tables:
            table_name = table[0]
            if table_name.startswith('accounts_'):
                table_groups['Accounts & Users'].append(table_name)
            elif table_name.startswith('content_'):
                table_groups['Content Management'].append(table_name)
            elif table_name.startswith('exam_sessions_'):
                table_groups['Exam Sessions'].append(table_name)
            elif table_name.startswith('ai_'):
                table_groups['AI & Doubts'].append(table_name)
            elif table_name.startswith('notes_'):
                table_groups['Notes & Syncing'].append(table_name)
            elif table_name.startswith('attendance_'):
                table_groups['Attendance & Violations'].append(table_name)
            elif table_name.startswith('analytics_'):
                table_groups['Analytics'].append(table_name)
            else:
                table_groups['Django Core'].append(table_name)

        # Display tables by category
        for category, table_list in table_groups.items():
            if not table_list:
                continue

            self.stdout.write(f"\n{Fore.CYAN}[TABLE GROUP] {category}{Style.RESET_ALL}")
            self.stdout.write("-" * 130)

            for table_name in table_list:
                # Get schema
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()

                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]

                # Display table info
                count_color = Fore.GREEN if count > 0 else Fore.YELLOW
                self.stdout.write(
                    f"  {Fore.WHITE}{table_name:<40}{Style.RESET_ALL} "
                    f"{count_color}({count} rows){Style.RESET_ALL}"
                )

                # Display columns
                for col in columns:
                    col_id, col_name, col_type, not_null, default, pk = col
                    pk_marker = f"{Fore.RED}[PK]{Style.RESET_ALL}" if pk else ""
                    nullable = (
                        f"{Fore.YELLOW}NULLABLE{Style.RESET_ALL}"
                        if not not_null else
                        f"{Fore.GREEN}NOT NULL{Style.RESET_ALL}"
                    )

                    self.stdout.write(
                        f"      |- {col_name:<35} {col_type:<20} {nullable:<15} {pk_marker}"
                    )

        # Summary statistics
        self.stdout.write("\n" + "=" * 130)
        self.stdout.write(
            Back.GREEN + Fore.BLACK +
            "DATABASE STATISTICS".center(130) +
            Style.RESET_ALL
        )
        self.stdout.write("=" * 130 + "\n")

        # Calculate stats
        total_tables = len([t for tables in table_groups.values() for t in tables])
        total_records = 0

        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        for (table_name,) in cursor.fetchall():
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            count = cursor.fetchone()[0]
            total_records += count

        self.stdout.write(f"{Fore.CYAN}[+] Total Tables: {Fore.WHITE}{total_tables}{Style.RESET_ALL}")
        self.stdout.write(f"{Fore.CYAN}[+] Total Records: {Fore.WHITE}{total_records}{Style.RESET_ALL}")
        self.stdout.write(f"{Fore.CYAN}[+] Database File: {Fore.WHITE}db.sqlite3{Style.RESET_ALL}")
        self.stdout.write(f"{Fore.CYAN}[+] Database Type: {Fore.WHITE}SQLite (Development){Style.RESET_ALL}")

        # Data breakdown
        self.stdout.write(f"\n{Fore.MAGENTA}Data Breakdown:{Style.RESET_ALL}")
        for category, table_list in table_groups.items():
            if not table_list:
                continue

            category_records = 0
            for table_name in table_list:
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                category_records += count

            bar_length = int(category_records / 5) if category_records > 0 else 0
            bar = "#" * bar_length

            self.stdout.write(
                f"  {category:<30} {Fore.CYAN}{bar:<20}{Style.RESET_ALL} "
                f"{category_records:>4} records"
            )

        self.stdout.write("\n" + "=" * 130 + "\n")

        conn.close()

        # Success message
        self.stdout.write(
            Back.GREEN + Fore.BLACK +
            "[SUCCESS] DATABASE READY & POPULATED".center(130) +
            Style.RESET_ALL
        )
        self.stdout.write("=" * 130 + "\n")
