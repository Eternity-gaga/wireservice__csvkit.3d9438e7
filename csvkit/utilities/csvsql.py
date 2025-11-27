#!/usr/bin/env python

import os
from pkg_resources import iter_entry_points
import sys

import agate
import agatesql  # noqa
from sqlalchemy import create_engine, dialects

from csvkit.cli import CSVKitUtility

DIALECTS = dialects.__all__ + tuple(e.name for e in iter_entry_points('sqlalchemy.dialects'))


class CSVSQL(CSVKitUtility):
    description = (
        'Generate SQL statements for one or more CSV files, or execute those statements directly on a database, and execute one or more SQL queries.'
        )
    override_flags = ['l', 'f']

    def add_arguments(self):
        self.argparser.add_argument(
            '--db', dest='connection_string',
            help='The database connection string to use. Example: sqlite:///database.db')
        self.argparser.add_argument(
            '--tables', dest='tables', action='store_true',
            help='Generate CREATE TABLE statements instead of INSERT')
        self.argparser.add_argument(
            '--no-constraints', dest='no_constraints', action='store_true',
            help='Generate schema without length limits or null checks')
        self.argparser.add_argument(
            '--no-create', dest='no_create', action='store_true',
            help='Skip creating a table')
        self.argparser.add_argument(
            '--insert', dest='insert', action='store_true',
            help='Include INSERT statements in the output')
        self.argparser.add_argument(
            '--dialect', dest='dialect', choices=DIALECTS,
            help='The dialect of SQL to generate')
        self.argparser.add_argument(
            '--query', dest='query',
            help='Execute a SQL query against the database')
        self.argparser.add_argument(
            '--table', dest='table_name',
            help='Specify a table name to use (default: inferred from filename)')

    def main(self):
        if self.args.query and not self.args.connection_string:
            self.argparser.error('--query requires --db')

        if not self.args.query and not self.input_files:
            self.argparser.error('You must specify at least one CSV file or --query')

        try:
            self._failsafe_main()
        except (agate.exceptions.DataTypeError, agate.exceptions.UnsupportedFormatError) as e:
            self.error_message(str(e))
        except Exception as e:
            self.error_message('An unexpected error occurred: {}'.format(str(e)))

    def _failsafe_main(self):
        if self.args.query:
            engine = create_engine(self.args.connection_string)
            with engine.connect() as connection:
                result = connection.execute(self.args.query)
                if result.returns_rows:
                    table = agate.Table.from_object(result)
                    table.to_csv(self.output_file, **self.writer_kwargs)
        else:
            tables = []
            for input_file in self.input_files:
                table = agate.Table.from_csv(input_file, **self.reader_kwargs)
                tables.append(table)

            if self.args.connection_string:
                engine = create_engine(self.args.connection_string)
                for i, table in enumerate(tables):
                    table_name = self.args.table_name or os.path.splitext(os.path.basename(self.input_files[i]))[0]
                    if not self.args.no_create:
                        table.to_sql(
                            engine,
                            table_name,
                            create=True,
                            constraints=not self.args.no_constraints,
                            dialect=self.args.dialect
                        )
                    if self.args.insert:
                        table.to_sql(
                            engine,
                            table_name,
                            create=False,
                            insert=True,
                            dialect=self.args.dialect
                        )
            else:
                for i, table in enumerate(tables):
                    table_name = self.args.table_name or os.path.splitext(os.path.basename(self.input_files[i]))[0]
                    if self.args.tables:
                        sql = table.sql_schema(
                            table_name,
                            dialect=self.args.dialect,
                            constraints=not self.args.no_constraints
                        )
                        self.output_file.write(sql + '\n')
                    else:
                        sql = table.sql_insert(
                            table_name,
                            dialect=self.args.dialect
                        )
                        self.output_file.write(sql + '\n')


def launch_new_instance():
    utility = CSVSQL()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
