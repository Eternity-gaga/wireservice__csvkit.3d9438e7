#!/usr/bin/env python

import agate

from csvkit.cli import CSVKitUtility


class CSVPy(CSVKitUtility):
    description = 'Load a CSV file into a CSV reader and then drop into a Python shell.'
    override_flags = ['l', 'zero', 'H']

    def add_arguments(self):
        self.argparser.add_argument('--dict', dest='as_dict', action='store_true',
                                    help='Load the CSV file into a DictReader.')
        self.argparser.add_argument('--agate', dest='as_agate', action='store_true',
                                    help='Load the CSV file into an agate table.')

    def main(self):
        """TODO: Implement this function"""
        import code
        import csv
        import sys
        from itertools import islice
    
        try:
            if self.args.as_dict:
                reader = csv.DictReader(self.input_file)
                data = list(reader)
                banner = "CSV data loaded as list of dictionaries. Available as 'data'."
            elif self.args.as_agate:
                table = agate.Table.from_csv(self.input_file)
                banner = "CSV data loaded as agate table. Available as 'table'."
            else:
                reader = csv.reader(self.input_file)
                data = list(reader)
                banner = "CSV data loaded as list of lists. Available as 'data'."
        
            # Prepare variables for the interactive shell
            variables = globals().copy()
            variables.update(locals())
        
            # Drop into interactive shell
            code.interact(banner=banner, local=variables)
        
        except Exception as e:
            sys.stderr.write(f"Error: {str(e)}\n")
            sys.exit(1)


def launch_new_instance():
    utility = CSVPy()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
