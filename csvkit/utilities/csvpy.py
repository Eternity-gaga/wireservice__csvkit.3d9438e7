#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVPy(CSVKitUtility):
    description = (
        'Load a CSV file into a CSV reader and then drop into a Python shell.')
    override_flags = ['l', 'zero', 'H']

    def add_arguments(self):
        """Add any additional command-line arguments"""
        pass

    def main(self):
        """Load CSV file and start interactive Python shell"""
        import code
        table = agate.Table.from_csv(self.input_file)
        code.interact(
            banner='CSV data available as variable "table".\n'
                   'Type "table.print_table()" to view or "help(table)" for more options.\n'
                   'Press Ctrl+D to exit.',
            local={'table': table}
        )


def launch_new_instance():
    utility = CSVPy()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
