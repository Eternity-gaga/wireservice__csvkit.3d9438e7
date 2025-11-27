#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVFormat(CSVKitUtility):
    description = 'Convert a CSV file to a custom output format.'
    override_flags = ['l', 'zero', 'H', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        """TODO: Implement this function"""
        self.argparser.add_argument('--out-tabs', dest='out_tabs', action='store_true',
                                  help='Use tabs as the delimiter for the output file.')
        self.argparser.add_argument('--out-delimiter', dest='out_delimiter', type=str,
                                  help='The delimiter for the output file.')
        self.argparser.add_argument('--out-quotechar', dest='out_quotechar', type=str,
                                  help='The quote character for the output file.')
        self.argparser.add_argument('--out-quoting', dest='out_quoting', type=int, choices=[0, 1, 2, 3],
                                  help='The quoting style for the output file. 0 = minimal, 1 = all, 2 = non-numeric, 3 = none.')
        self.argparser.add_argument('--out-doublequote', dest='out_doublequote', action='store_true',
                                  help='Whether or not double quotes are doubled in the output file.')
        self.argparser.add_argument('--out-escapechar', dest='out_escapechar', type=str,
                                  help='The escape character for the output file.')
        self.argparser.add_argument('--out-lineterminator', dest='out_lineterminator', type=str,
                                  help='The line terminator for the output file.')

    def _extract_csv_writer_kwargs(self):
        kwargs = {}

        if self.args.out_tabs:
            kwargs['delimiter'] = '\t'
        elif self.args.out_delimiter:
            kwargs['delimiter'] = self.args.out_delimiter

        for arg in ('quotechar', 'quoting', 'doublequote', 'escapechar', 'lineterminator'):
            value = getattr(self.args, 'out_%s' % arg)
            if value is not None:
                kwargs[arg] = value

        return kwargs

    def main(self):
        reader = agate.csv.reader(self.skip_lines(), **self.reader_kwargs)
        writer = agate.csv.writer(self.output_file, **self.writer_kwargs)
        writer.writerows(reader)


def launch_new_instance():
    utility = CSVFormat()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
