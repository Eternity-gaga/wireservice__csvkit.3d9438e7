#!/usr/bin/env python

from csvkit.exceptions import CSVTestException, LengthMismatchError


def join_rows(rows, joiner=' '):
    """
    Given a series of rows, return them as a single row where the inner edge cells are merged. By default joins with a single space character, but you can specify new-line, empty string, or anything else with the 'joiner' kwarg.
    """
    if not rows:
        return []
    
    if len(rows) == 1:
        return rows[0]
    
    result = []
    # Add all elements from first row except last
    result.extend(rows[0][:-1])
    
    # Join adjacent edge cells from all middle rows
    for i in range(len(rows) - 1):
        joined = rows[i][-1] + joiner + rows[i+1][0]
        result.append(joined)
        # Add all elements from next row except first
        result.extend(rows[i+1][1:-1])
    
    # Handle case where last row has only one element (already joined)
    if len(rows[-1]) > 1:
        result.append(rows[-1][-1])
    
    return result


class RowChecker(object):
    """
    Iterate over rows of a CSV producing cleaned rows and storing error rows.
    """

    def __init__(self, reader):
        """TODO: Implement this function"""
        self.reader = reader
        self.errors = []
        self.rows_joined = 0
        self.joins = 0
        self.column_names = reader.fieldnames

    def checked_rows(self):
        """
        A generator which yields rows which are ready to write to output.
        """
        length = len(self.column_names)
        line_number = self.reader.line_num
        joinable_row_errors = []

        for row in self.reader:

            line_number = self.reader.line_num
