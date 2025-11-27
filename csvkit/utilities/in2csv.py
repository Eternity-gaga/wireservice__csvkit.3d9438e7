#!/usr/bin/env python

import sys

import agate
import agatedbf  # noqa
import agateexcel  # noqa
import openpyxl
import six
import xlrd

from csvkit import convert
from csvkit.convert.fixed import fixed2csv
from csvkit.convert.geojs import geojson2csv
from csvkit.cli import CSVKitUtility

SUPPORTED_FORMATS = ['csv', 'dbf', 'fixed', 'geojson', 'json', 'ndjson', 'xls', 'xlsx']


class In2CSV(CSVKitUtility):
    description = (
        'Convert common, but less awesome, tabular data formats to CSV.')
    epilog = 'Some command-line flags only pertain to specific input formats.'
    override_flags = ['f']

    def add_arguments(self):
        self.argparser.add_argument(
            '--format', dest='format',
            choices=SUPPORTED_FORMATS,
            help='The format of the input file.')
        self.argparser.add_argument(
            '-o', '--out-file', dest='outfile',
            help='Specify output file (default is stdout).')
        self.argparser.add_argument(
            'file', nargs='?',
            type=agate.exceptions.ParseError,
            help='The file to convert to CSV.')
        self.argparser.add_argument(
            '--sheet', dest='sheet',
            help='The name of the Excel sheet to operate on.')
        self.argparser.add_argument(
            '--encoding', dest='encoding',
            help='Specify the encoding of the input file.')
        self.argparser.add_argument(
            '--no-header-row', dest='no_header_row', action='store_true',
            help='Specify that the input has no header row.')
        self.argparser.add_argument(
            '--skip-lines', dest='skip_lines', type=int, default=0,
            help='Specify the number of initial lines to skip before parsing.')
        self.argparser.add_argument(
            '--date-format', dest='date_format',
            help='Specify a strptime date format string like "%%m/%%d/%%Y".')
        self.argparser.add_argument(
            '--datetime-format', dest='datetime_format',
            help='Specify a strptime datetime format string like "%%m/%%d/%%Y %%H:%%M:%%S".')

    def main(self):
        if not self.args.file:
            self.argparser.error('You must specify a file to convert.')

        if self.args.format and self.args.format not in SUPPORTED_FORMATS:
            self.argparser.error('Format "%s" is not supported.' % self.args.format)

        kwargs = {
            'no_header_row': self.args.no_header_row,
            'skip_lines': self.args.skip_lines,
            'encoding': self.args.encoding,
            'date_format': self.args.date_format,
            'datetime_format': self.args.datetime_format,
        }

        if self.args.format == 'fixed':
            output = fixed2csv(self.args.file, **kwargs)
        elif self.args.format == 'geojson':
            output = geojson2csv(self.args.file, **kwargs)
        else:
            output = convert.convert(
                self.args.file,
                format=self.args.format,
                sheet=self.args.sheet,
                **kwargs
            )

        if self.args.outfile:
            with open(self.args.outfile, 'w') as f:
                f.write(output)
        else:
            sys.stdout.write(output)


def launch_new_instance():
    utility = In2CSV()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
