#!/usr/bin/env python

import os

import agate

from csvkit.cli import CSVKitUtility, make_default_headers


class CSVStack(CSVKitUtility):
    description = 'Stack up the rows from multiple CSV files, optionally adding a grouping value.'
    override_flags = ['f', 'K', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        """TODO: Implement this function"""
        self.argparser.add_argument('input_paths', metavar='FILE', nargs='+', help='The CSV files to operate on.')
        self.argparser.add_argument('--group-by-filenames', dest='group_by_filenames', action='store_true',
                                  help='Add a column with the source filename for each row.')
        self.argparser.add_argument('--groups', dest='groups',
                                  help='Add a column with the specified group name for each row from each file.')
        self.argparser.add_argument('--group-name', dest='group_name',
                                  help='The name of the grouping column when using --groups or --group-by-filenames.')
        self.argparser.add_argument('--no-header-row', dest='no_header_row', action='store_true',
                                  help='Specifies that the input CSV file has no header row.')

    def main(self):
        self.input_files = []

        for path in self.args.input_paths:
            self.input_files.append(self._open_input_file(path))

        if not self.input_files:
            self.argparser.error('You must specify at least one file to stack.')

        if self.args.group_by_filenames:
            groups = [os.path.split(f.name)[1] for f in self.input_files]
        elif self.args.groups:
            groups = self.args.groups.split(',')

            if len(groups) != len(self.input_files):
                self.argparser.error('The number of grouping values must be equal to the number of CSV files being stacked.')
        else:
            groups = None

        group_name = self.args.group_name if self.args.group_name else 'group'

        output = agate.csv.writer(self.output_file, **self.writer_kwargs)

        for i, f in enumerate(self.input_files):
            rows = agate.csv.reader(f, **self.reader_kwargs)

            # If we have header rows, use them
            if not self.args.no_header_row:
                headers = next(rows, [])

                if i == 0:
                    if groups:
                        headers.insert(0, group_name)

                    output.writerow(headers)
            # If we don't generate simple column names based on first row
            else:
                row = next(rows, [])

                headers = make_default_headers(len(row))

                if i == 0:
                    if groups:
                        headers.insert(0, group_name)

                    output.writerow(headers)

                if groups:
                    row.insert(0, groups[i])

                output.writerow(row)

            for row in rows:
                if groups:
                    row.insert(0, groups[i])

                output.writerow(row)

            f.close()


def launch_new_instance():
    utility = CSVStack()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
