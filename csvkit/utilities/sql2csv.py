#!/usr/bin/env python

import agate
from sqlalchemy import create_engine

from csvkit.cli import CSVKitUtility


class SQL2CSV(CSVKitUtility):
    description = (
        'Execute an SQL query on a database and output the result to a CSV file.'
        )
    override_flags = (
        'f,b,d,e,H,K,L,p,q,S,t,u,z,date-format,datetime-format,zero'.split(',')
        )

    def add_arguments(self):
        """Add command-line arguments for database connection and query."""
        self.argparser.add_argument(
            'connection',
            help='Database connection string (e.g. "postgresql://user:password@host:port/dbname")'
        )
        self.argparser.add_argument(
            'query',
            help='SQL query to execute'
        )
        self.argparser.add_argument(
            '--encoding',
            help='Specify the encoding of the input file'
        )

    def main(self):
        """Execute SQL query and output results as CSV."""
        engine = create_engine(self.args.connection)
        connection = engine.connect()
        
        try:
            result = connection.execute(self.args.query)
            rows = result.fetchall()
            column_names = result.keys()
            
            table = agate.Table(rows, column_names)
            table.to_csv(self.output_file, encoding=self.args.encoding)
        finally:
            connection.close()


def launch_new_instance():
    utility = SQL2CSV()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
