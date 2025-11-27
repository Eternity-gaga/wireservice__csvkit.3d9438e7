#!/usr/bin/env python

import argparse
import bz2
import codecs
import gzip
import itertools
import os.path
import sys

import agate
import six

from csvkit.exceptions import ColumnIdentifierError, RequiredHeaderError


class LazyFile(six.Iterator):
    """
    A proxy for a File object that delays opening it until
    a read method is called.

    Currently this implements only the minimum methods to be useful,
    but it could easily be expanded.
    """

    def __init__(self, init, *args, **kwargs):
        self.init = init
        self.f = None
        self._is_lazy_opened = False

        self._lazy_args = args
        self._lazy_kwargs = kwargs

    def __getattr__(self, name):
        if not self._is_lazy_opened:
            self.f = self.init(*self._lazy_args, **self._lazy_kwargs)
            self._is_lazy_opened = True

        return getattr(self.f, name)

    def __iter__(self):
        return self

    def close(self):
        if self._is_lazy_opened:
            self.f.close()
            self.f = None
            self._is_lazy_opened = False

    def __next__(self):
        if not self._is_lazy_opened:
            self.f = self.init(*self._lazy_args, **self._lazy_kwargs)
            self._is_lazy_opened = True

        return next(self.f)


class CSVKitUtility(object):
    description = ''
    epilog = ''
    override_flags = ''
    buffers_input = False

    def __init__(self, args=None, output_file=None):
        """
        Perform argument processing and other setup for a CSVKitUtility.
        """
        self.args = args
        self.output_file = output_file
        self.parser = self._init_common_parser()
        self.add_arguments()
        self._install_exception_handler()

    def add_arguments(self):
        """
        Called upon initialization once the parser for common arguments has been constructed.

        Should be overriden by individual utilities.
        """
        pass

    def run(self):
        """
        A wrapper around the main loop of the utility which handles opening and
        closing files.
        """
        try:
            if self.buffers_input:
                self.input_file = self._open_input_file(self.args.input_path)
            self.main()
        finally:
            if hasattr(self, 'input_file'):
                self.input_file.close()

    def main(self):
        """
        Main loop of the utility.

        Should be overriden by individual utilities and explicitly called by the executing script.
        """
        pass

    def _init_common_parser(self):
        """
        Prepare a base argparse argument parser so that flags are consistent across different shell command tools.
        If you want to constrain which common args are present, you can pass a string for 'omitflags'. Any argument
        whose single-letter form is contained in 'omitflags' will be left out of the configured parser. Use 'f' for
        file.
        """
        parser = argparse.ArgumentParser(description=self.description, epilog=self.epilog)
        
        if 'f' not in self.override_flags:
            parser.add_argument('input_path', nargs='?', default='-',
                              help='The CSV file to operate on. If omitted, will accept input on STDIN.')
        
        # Add other common flags here based on override_flags
        return parser

    def _open_input_file(self, path):
        """
        Open the input file specified on the command line.
        """
        if path == '-':
            return LazyFile(sys.stdin)

        _, ext = os.path.splitext(path)
        
        if ext == '.gz':
            return LazyFile(gzip.open, path, 'rt')
        elif ext == '.bz2':
            return LazyFile(bz2.open, path, 'rt')
        else:
            return LazyFile(codecs.open, path, 'r', encoding='utf-8')

    def _extract_csv_reader_kwargs(self):
        """
        Extracts those from the command-line arguments those would should be passed through to the input CSV reader(s).
        """
        kwargs = {}
        if hasattr(self.args, 'delimiter'):
            kwargs['delimiter'] = self.args.delimiter
        if hasattr(self.args, 'quotechar'):
            kwargs['quotechar'] = self.args.quotechar
        if hasattr(self.args, 'doublequote'):
            kwargs['doublequote'] = self.args.doublequote
        if hasattr(self.args, 'escapechar'):
            kwargs['escapechar'] = self.args.escapechar
        if hasattr(self.args, 'quoting'):
            kwargs['quoting'] = self.args.quoting
        if hasattr(self.args, 'skipinitialspace'):
            kwargs['skipinitialspace'] = self.args.skipinitialspace
        return kwargs

    def _extract_csv_writer_kwargs(self):
        """
        Extracts those from the command-line arguments those would should be passed through to the output CSV writer.
        """
        kwargs = {}
        if hasattr(self.args, 'delimiter'):
            kwargs['delimiter'] = self.args.delimiter
        if hasattr(self.args, 'quotechar'):
            kwargs['quotechar'] = self.args.quotechar
        if hasattr(self.args, 'doublequote'):
            kwargs['doublequote'] = self.args.doublequote
        if hasattr(self.args, 'escapechar'):
            kwargs['escapechar'] = self.args.escapechar
        if hasattr(self.args, 'quoting'):
            kwargs['quoting'] = self.args.quoting
        return kwargs

    def _install_exception_handler(self):
        """
        Installs a replacement for sys.excepthook, which handles pretty-printing uncaught exceptions.
        """
        def exception_handler(type, value, traceback):
            if isinstance(value, RequiredHeaderError):
                sys.stderr.write('%s\n' % str(value))
                sys.exit(1)
            elif isinstance(value, ColumnIdentifierError):
                sys.stderr.write('%s\n' % str(value))
                sys.exit(1)
            else:
                sys.__excepthook__(type, value, traceback)

        sys.excepthook = exception_handler

    def get_column_types(self):
        """TODO: Implement this function"""
        pass

    def get_column_offset(self):
        """TODO: Implement this function"""
        pass

    def skip_lines(self):
        """TODO: Implement this function"""
        pass

    def get_rows_and_column_names_and_column_ids(self, **kwargs):
        """TODO: Implement this function"""
        pass

    def print_column_names(self):
        """
        Pretty-prints the names and indices of all columns to a file-like object (usually sys.stdout).
        """
        pass


def make_default_headers(n):
    """
    Make a set of simple, default headers for files that are missing them.
    """
    return tuple(agate.utils.letter_name(i) for i in range(n))


def match_column_identifier(column_names, c, column_offset=1):
    """
    Determine what column a single column id (name or index) matches in a series of column names.
    Note that integer values are *always* treated as positional identifiers. If you happen to have
    column names which are also integers, you must specify them using a positional index.
    """
    if isinstance(c, six.string_types) and not c.isdigit() and c in column_names:
        return column_names.index(c)
    else:
        try:
            c = int(c) - column_offset
        # Fail out if neither a column name nor an integer
        except:
            raise ColumnIdentifierError("Column '%s' is invalid. It is neither an integer nor a column name. Column names are: %s" % (c, repr(column_names)[1:-1]))

        # Fail out if index is 0-based
        if c < 0:
            raise ColumnIdentifierError("Column 0 is invalid. Columns are 1-based.")

        # Fail out if index is out of range
        if c >= len(column_names):
            raise ColumnIdentifierError("Column %i is invalid. The last column is '%s' at index %i." % (c, column_names[-1], len(column_names) - 1))

    return c


def parse_column_identifiers(ids, column_names, column_offset=1, excluded_columns=None):
    """
    Parse a comma-separated list of column indices AND/OR names into a list of integer indices.
    Ranges of integers can be specified with two integers separated by a '-' or ':' character. Ranges of
    non-integers (e.g. column names) are not supported.
    Note: Column indices are 1-based.
    """
    if not column_names:
        return []

    if not ids and not excluded_columns:
        return range(len(column_names))

    if ids:
        columns = []

        for c in ids.split(','):
            try:
                columns.append(match_column_identifier(column_names, c, column_offset))
            except ColumnIdentifierError:
                if ':' in c:
                    a, b = c.split(':', 1)
                elif '-' in c:
                    a, b = c.split('-', 1)
                else:
                    raise

                try:
                    if a:
                        a = int(a)
                    else:
                        a = 1
                    if b:
                        b = int(b) + 1
                    else:
                        b = len(column_names) + 1

                except ValueError:
                    raise ColumnIdentifierError("Invalid range %s. Ranges must be two integers separated by a - or : character.")

                for x in range(a, b):
                    columns.append(match_column_identifier(column_names, x, column_offset))
    else:
        columns = range(len(column_names))

    excludes = []

    if excluded_columns:
        for c in excluded_columns.split(','):
            try:
                excludes.append(match_column_identifier(column_names, c, column_offset))
            except ColumnIdentifierError:
                if ':' in c:
                    a, b = c.split(':', 1)
                elif '-' in c:
                    a, b = c.split('-', 1)
                else:
                    raise

                try:
                    if a:
                        a = int(a)
                    else:
                        a = 1
                    if b:
                        b = int(b) + 1
                    else:
                        b = len(column_names)

                except ValueError:
                    raise ColumnIdentifierError("Invalid range %s. Ranges must be two integers separated by a - or : character.")

                for x in range(a, b):
                    excludes.append(match_column_identifier(column_names, x, column_offset))

    return [c for c in columns if c not in excludes]
