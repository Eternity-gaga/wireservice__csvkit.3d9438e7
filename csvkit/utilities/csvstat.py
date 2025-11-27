#!/usr/bin/env python

import codecs
from collections import OrderedDict
from decimal import Decimal
import warnings

import agate
from babel.numbers import format_decimal
import six

from csvkit.cli import CSVKitUtility, parse_column_identifiers

NoneType = type(None)

OPERATIONS = OrderedDict([
    ('type', {
        'aggregation': None,
        'label': 'Type of data: '
    }),
    ('nulls', {
        'aggregation': agate.HasNulls,
        'label': 'Contains null values: '
    }),
    ('unique', {
        'aggregation': None,
        'label': 'Unique values: '
    }),
    ('min', {
        'aggregation': agate.Min,
        'label': 'Smallest value: '
    }),
    ('max', {
        'aggregation': agate.Max,
        'label': 'Largest value: '
    }),
    ('sum', {
        'aggregation': agate.Sum,
        'label': 'Sum: '
    }),
    ('mean', {
        'aggregation': agate.Mean,
        'label': 'Mean: '
    }),
    ('median', {
        'aggregation': agate.Median,
        'label': 'Median: '
    }),
    ('stdev', {
        'aggregation': agate.StDev,
        'label': 'StDev: '
    }),
    ('len', {
        'aggregation': agate.MaxLength,
        'label': 'Longest value: '
    }),
    ('freq', {
        'aggregation': None,
        'label': 'Most common values: '
    })
])


class CSVStat(CSVKitUtility):
    description = 'Print descriptive statistics for each column in a CSV file.'
    override_flags = ['l', 'L', 'date-format', 'datetime-format']

    def add_arguments(self):
        self.argparser.add_argument(
            '-c', '--columns', dest='columns',
            help='A comma separated list of column indices or names to be examined. Defaults to all columns.')
        self.argparser.add_argument(
            '--freq-count', dest='freq_count', type=int, default=5,
            help='The number of most frequent values to display.')
        self.argparser.add_argument(
            '--csv', dest='output_csv', action='store_true',
            help='Output stats in CSV format.')

    def main(self):
        if self.args.columns:
            column_ids = parse_column_identifiers(
                self.args.columns, self.input_file.column_names, self.args.zero_based)
        else:
            column_ids = range(len(self.input_file.column_names))

        table = agate.Table.from_csv(self.input_file)

        stats = {}
        for column_id in column_ids:
            stats[column_id] = self.calculate_stats(table, column_id, freq_count=self.args.freq_count)

        if self.args.output_csv:
            self.print_csv(table, column_ids, stats)
        else:
            self.print_stats(table, column_ids, stats)

    def print_one(self, table, column_id, operation, label=True, **kwargs):
        column_name = table.columns[column_id].name
        op = OPERATIONS[operation]

        if label:
            self.output_file.write('%s%s: ' % (' ' * 4, column_name))
            self.output_file.write(op['label'])

        if operation == 'type':
            value = get_type(table, column_id, **kwargs)
        elif operation == 'unique':
            value = get_unique(table, column_id, **kwargs)
        elif operation == 'freq':
            freq_table = get_freq(table, column_id, **kwargs)
            for row in freq_table.rows:
                self.output_file.write('\n%s%s%s: %s' % (
                    ' ' * 8,
                    row[column_name],
                    ' (%.2f%%)' % (100 * row['Count'] / table.columns[column_id].values_distinct().count()),
                    row['Count']))
            return
        else:
            aggregation = op['aggregation']()
            value = table.aggregate(aggregation.prepare(table.columns[column_id]))

        if isinstance(value, (Decimal, float)):
            value = format_decimal(value, locale='en_US')
        elif isinstance(value, (NoneType)):
            value = 'N/A'

        self.output_file.write('%s\n' % value)

    def calculate_stats(self, table, column_id, **kwargs):
        stats = {}

        for operation in OPERATIONS:
            if OPERATIONS[operation]['aggregation'] is not None or operation in ('type', 'unique', 'freq'):
                try:
                    self.print_one(table, column_id, operation, label=False, **kwargs)
                    stats[operation] = True
                except:
                    stats[operation] = False

        return stats

    def print_stats(self, table, column_ids, stats):
        for column_id in column_ids:
            column_name = table.columns[column_id].name
            self.output_file.write('%s. %s\n' % (column_id + (1 if not self.args.zero_based else 0), column_name))

            for operation in OPERATIONS:
                if stats[column_id].get(operation, False):
                    self.print_one(table, column_id, operation, **kwargs)

            self.output_file.write('\n')

    def print_csv(self, table, column_ids, stats):
        self.output_file.write('column_id,column_name,statistic,value\n')

        for column_id in column_ids:
            column_name = table.columns[column_id].name

            for operation in OPERATIONS:
                if stats[column_id].get(operation, False):
                    if operation == 'freq':
                        freq_table = get_freq(table, column_id, freq_count=self.args.freq_count)
                        for row in freq_table.rows:
                            self.output_file.write('%s,%s,%s: %s,%s\n' % (
                                column_id + (1 if not self.args.zero_based else 0),
                                column_name,
                                operation,
                                row[column_name],
                                row['Count']))
                    else:
                        try:
                            if operation == 'type':
                                value = get_type(table, column_id)
                            elif operation == 'unique':
                                value = get_unique(table, column_id)
                            else:
                                aggregation = OPERATIONS[operation]['aggregation']()
                                value = table.aggregate(aggregation.prepare(table.columns[column_id]))

                            self.output_file.write('%s,%s,%s,%s\n' % (
                                column_id + (1 if not self.args.zero_based else 0),
                                column_name,
                                operation,
                                value))
                        except:
                            pass


def get_type(table, column_id, **kwargs):
    return '%s' % table.columns[column_id].data_type.__class__.__name__


def get_unique(table, column_id, **kwargs):
    return len(table.columns[column_id].values_distinct())


def get_freq(table, column_id, freq_count=5, **kwargs):
    return table.pivot(column_id).order_by('Count', reverse=True).limit(freq_count)


def launch_new_instance():
    """TODO: Implement this function"""
    utility = CSVStat()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
