#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVFormat(CSVKitUtility):
    description = 'Convert a CSV file to a custom output format.'
    override_flags = ['l', 'zero', 'H', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        """Add command-line arguments for CSV formatting options."""
        self.argparser.add_argument(
            '--delimiter', dest='delimiter',
            help='Delimiting character of the input CSV file.')
        self.argparser.add_argument(
            '--quotechar', dest='quotechar',
            help='Character used to quote strings in the input CSV file.')
        self.argparser.add_argument(
            '--doublequote', action='store_true', dest='doublequote',
            help='Whether or not to double quote strings in the output.')
        self.argparser.add_argument(
            '--escapechar', dest='escapechar',
            help='Character used to escape the delimiter if --quoting 3 ("none") is specified.')
        self.argparser.add_argument(
            '--quoting', dest='quoting', type=int, choices=[0, 1, 2, 3],
            help='Quoting style (0-3).')
        self.argparser.add_argument(
            '--lineterminator', dest='lineterminator',
            help='Character used to terminate lines.')

    def _extract_csv_writer_kwargs(self):
        """Extract CSV writer formatting options from arguments."""
        kwargs = {}
        
        if self.args.delimiter:
            kwargs['delimiter'] = self.args.delimiter
        if self.args.quotechar:
            kwargs['quotechar'] = self.args.quotechar
        if self.args.doublequote:
            kwargs['doublequote'] = self.args.doublequote
        if self.args.escapechar:
            kwargs['escapechar'] = self.args.escapechar
        if self.args.quoting is not None:
            kwargs['quoting'] = self.args.quoting
        if self.args.lineterminator:
            kwargs['lineterminator'] = self.args.lineterminator
            
        return kwargs

    def main(self):
        """Read input CSV and write formatted output."""
        kwargs = self._extract_csv_writer_kwargs()
        
        input_file = self.skip_lines()
        reader = agate.csv.reader(input_file, **kwargs)
        writer = agate.csv.writer(self.output_file, **kwargs)
        
        for row in reader:
            writer.writerow(row)


def launch_new_instance():
    utility = CSVFormat()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
