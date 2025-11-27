#!/usr/bin/env python

import agate
from sqlalchemy import create_engine

from csvkit.cli import CSVKitUtility


class SQL2CSV(CSVKitUtility):
    description = 'Execute an SQL query on a database and output the result to a CSV file.'
    override_flags = 'f,b,d,e,H,K,L,p,q,S,t,u,z,date-format,datetime-format,zero'.split(',')

    def add_arguments(self):
        self.argparser.add_argument('--db', dest='connection_string', default='sqlite://',
                                    help='An sqlalchemy connection string to connect to a database.',)
        self.argparser.add_argument(metavar="FILE", nargs='?', dest='input_path',
                                    help='The file to use as SQL query. If both FILE and QUERY are omitted, query will be read from STDIN.')
        self.argparser.add_argument('--query', default=None,
                                    help="The SQL query to execute. If specified, it overrides FILE and STDIN.")
        self.argparser.add_argument('-e', '--encoding', dest='encoding', default='utf-8',
                                    help='Specify the encoding of the input query file.')
        self.argparser.add_argument('-H', '--no-header-row', dest='no_header_row', action='store_true',
                                    help='Do not output column names.')

        self.argparser.set_defaults(
            delimiter=None,
            doublequote=None,
            escapechar=None,
            encoding='utf-8',
            field_size_limit=None,
            quotechar=None,
            quoting=None,
            skipinitialspace=None,
            tabs=None,
        )

    def main(self):
        """TODO: Implement this function"""
        # Get the query
        if self.args.query:
            query = self.args.query
        elif self.args.input_path:
            with open(self.args.input_path, 'r', encoding=self.args.encoding) as f:
                query = f.read()
        else:
            query = self.input_file.read()

        # Connect to database
        engine = create_engine(self.args.connection_string)
        connection = engine.connect()

        try:
            # Execute query and get results as table
            result = connection.execute(query)
            table = agate.Table.from_object(result)

            # Output as CSV
            output_args = {
                'output': self.output_file,
                'delimiter': self.args.delimiter,
                'doublequote': self.args.doublequote,
                'escapechar': self.args.escapechar,
                'quotechar': self.args.quotechar,
                'quoting': self.args.quoting,
                'skipinitialspace': self.args.skipinitialspace,
                'tabs': self.args.tabs,
            }

            if not self.args.no_header_row:
                table.to_csv(**output_args)
            else:
                table.to_csv(header=False, **output_args)
        finally:
            connection.close()


def launch_new_instance():
    """TODO: Implement this function"""
    utility = SQL2CSV()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
