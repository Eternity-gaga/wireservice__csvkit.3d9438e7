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
    description = 'Convert common, but less awesome, tabular data formats to CSV.'
    epilog = 'Some command-line flags only pertain to specific input formats.'
    override_flags = ['f']

    def add_arguments(self):
        # I feel that there ought to be a better way to do this across Python 2 and 3.
        def option_parser(bytestring):
            if six.PY2:
                return bytestring.decode(sys.getfilesystemencoding())
            else:
                return bytestring

        self.argparser.add_argument(metavar="FILE", nargs='?', dest='input_path',
                                    help='The CSV file to operate on. If omitted, will accept input on STDIN.')
        self.argparser.add_argument('-f', '--format', dest='filetype',
                                    help='The format of the input file. If not specified will be inferred from the file type. Supported formats: %s.' % ', '.join(sorted(SUPPORTED_FORMATS)))
        self.argparser.add_argument('-s', '--schema', dest='schema',
                                    help='Specify a CSV-formatted schema file for converting fixed-width files.  See documentation for details.')
        self.argparser.add_argument('-k', '--key', dest='key',
                                    help='Specify a top-level key to use look within for a list of objects to be converted when processing JSON.')
        self.argparser.add_argument('-n', '--names', dest='names_only', action='store_true',
                                    help='Display sheet names from the input Excel file.')
        self.argparser.add_argument('--sheet', dest='sheet', type=option_parser,
                                    help='The name of the Excel sheet to operate on.')
        self.argparser.add_argument('-y', '--snifflimit', dest='sniff_limit', type=int,
                                    help='Limit CSV dialect sniffing to the specified number of bytes. Specify "0" to disable sniffing entirely.')
        self.argparser.add_argument('-I', '--no-inference', dest='no_inference', action='store_true',
                                    help='Disable type inference (and --locale, --date-format, --datetime-format) when parsing CSV input.')

    def main(self):
        """Convert input file to CSV based on format and arguments."""
        if self.args.names_only:
            if not self.args.filetype:
                self.args.filetype = 'xls' if self.args.input_path and self.args.input_path.endswith('.xls') else 'xlsx'

            if self.args.filetype not in ('xls', 'xlsx'):
                self.argparser.error('You must specify an Excel file format (xls or xlsx) when using --names.')

            if self.args.input_path:
                with open(self.args.input_path, 'rb') as f:
                    sheets = convert.get_xls_sheet_names(f, self.args.filetype)
            else:
                sheets = convert.get_xls_sheet_names(sys.stdin.buffer, self.args.filetype)

            for sheet in sheets:
                self.output_file.write(sheet + '\n')
            return

        if self.args.input_path:
            with open(self.args.input_path, 'rb') as f:
                if not self.args.filetype:
                    self.args.filetype = convert.guess_format(self.args.input_path)

                if self.args.filetype not in SUPPORTED_FORMATS:
                    self.argparser.error('Input file type "%s" is not supported.' % self.args.filetype)

                if self.args.filetype == 'fixed':
                    if not self.args.schema:
                        self.argparser.error('You must specify a schema file when converting fixed-width files.')
                    table = fixed2csv(f, self.args.schema, sniff_limit=self.args.sniff_limit)
                elif self.args.filetype == 'geojson':
                    table = geojson2csv(f, self.args.key)
                else:
                    table = convert.convert(f, self.args.filetype, sheet=self.args.sheet, key=self.args.key,
                                          sniff_limit=self.args.sniff_limit, no_inference=self.args.no_inference,
                                          **self.reader_kwargs)
        else:
            if not self.args.filetype:
                self.argparser.error('You must specify an input format when reading from STDIN.')

            if self.args.filetype not in SUPPORTED_FORMATS:
                self.argparser.error('Input file type "%s" is not supported.' % self.args.filetype)

            if self.args.filetype == 'fixed':
                if not self.args.schema:
                    self.argparser.error('You must specify a schema file when converting fixed-width files.')
                table = fixed2csv(sys.stdin.buffer, self.args.schema, sniff_limit=self.args.sniff_limit)
            elif self.args.filetype == 'geojson':
                table = geojson2csv(sys.stdin.buffer, self.args.key)
            else:
                table = convert.convert(sys.stdin.buffer, self.args.filetype, sheet=self.args.sheet, key=self.args.key,
                                      sniff_limit=self.args.sniff_limit, no_inference=self.args.no_inference,
                                      **self.reader_kwargs)

        if table:
            table.to_csv(self.output_file, **self.writer_kwargs)


def launch_new_instance():
    utility = In2CSV()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
