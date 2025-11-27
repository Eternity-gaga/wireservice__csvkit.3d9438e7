#!/usr/bin/env python

import os

import agate

from csvkit.cli import CSVKitUtility, make_default_headers


class CSVStack(CSVKitUtility):
    description = 'Stack up the rows from multiple CSV files, optionally adding a grouping value.'
    override_flags = ['f', 'K', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument(metavar="FILE", nargs='+', dest='input_paths', default=['-'],
                                    help='The CSV file(s) to operate on. If omitted, will accept input on STDIN.')
        self.argparser.add_argument('-g', '--groups', dest='groups',
                                    help='A comma-separated list of values to add as "grouping factors", one for each CSV being stacked. These will be added to the stacked CSV as a new column. You may specify a name for the grouping column using the -n flag.')
        self.argparser.add_argument('-n', '--group-name', dest='group_name',
                                    help='A name for the grouping column, e.g. "year". Only used when also specifying -g.')
        self.argparser.add_argument('--filenames', dest='group_by_filenames', action='store_true',
                                    help='Use the filename of each input file as its grouping value. When specified, -g will be ignored.')

    def main(self):
        """TODO: Implement this function"""
        tables = []
        grouping_values = []

        # Handle grouping options
        if self.args.group_by_filenames:
            grouping_values = [os.path.basename(p) for p in self.args.input_paths]
        elif self.args.groups:
            grouping_values = self.args.groups.split(',')

        # Read input files
        for i, path in enumerate(self.args.input_paths):
            table = agate.Table.from_csv(path, skip_lines=self.args.skip_lines, column_types=self.get_column_types(),
                                        sniff_limit=self.args.sniff_limit, encoding=self.args.encoding)

            # Add grouping column if specified
            if grouping_values and i < len(grouping_values):
                group_value = grouping_values[i]
                group_name = self.args.group_name or 'group'
            
                # Create new column with group value
                new_column = agate.Column(agate.Text(), lambda r: group_value)
                table = table.compute([(group_name, new_column)])
            
                # Reorder columns to put group column first
                column_names = [group_name] + [name for name in table.column_names if name != group_name]
                table = table.select(column_names)

            tables.append(table)

        # Stack all tables
        stacked = agate.Table.merge(tables)

        # Output the result
        stacked.to_csv(self.output_file, **self.writer_kwargs)


def launch_new_instance():
    utility = CSVStack()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
