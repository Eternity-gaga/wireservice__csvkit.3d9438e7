#!/usr/bin/env python

import codecs
import datetime

try:
    from collections import OrderedDict
    import json
except ImportError:
    from ordereddict import OrderedDict
    import simplejson as json

import agate
import six

from csvkit.cli import CSVKitUtility, match_column_identifier


class CSVJSON(CSVKitUtility):
    description = 'Convert a CSV file into JSON (or GeoJSON).'
    override_flags = ['H']
    buffers_input = True

    def add_arguments(self):
        self.argparser.add_argument('-i', '--indent', dest='indent', type=int, default=None,
                                    help='Indent the output JSON this many spaces. Disabled by default.')
        self.argparser.add_argument('-k', '--key', dest='key', type=str, default=None,
                                    help='Output JSON as an array of objects keyed by a given column, KEY, rather than as a list. All values in the column must be unique. If --lat and --lon are also specified, this column will be used as GeoJSON Feature ID.')
        self.argparser.add_argument('--lat', dest='lat', type=str, default=None,
                                    help='A column index or name containing a latitude. Output will be GeoJSON instead of JSON. Only valid if --lon is also specified.')
        self.argparser.add_argument('--lon', dest='lon', type=str, default=None,
                                    help='A column index or name containing a longitude. Output will be GeoJSON instead of JSON. Only valid if --lat is also specified.')
        self.argparser.add_argument('--crs', dest='crs', type=str, default=None,
                                    help='A coordinate reference system string to be included with GeoJSON output. Only valid if --lat and --lon are also specified.')
        self.argparser.add_argument('--stream', dest='streamOutput', action='store_true',
                                    help='Output JSON as a stream of newline-separated objects, rather than an as an array.')
        self.argparser.add_argument('-y', '--snifflimit', dest='sniff_limit', type=int,
                                    help='Limit CSV dialect sniffing to the specified number of bytes. Specify "0" to disable sniffing entirely.')
        self.argparser.add_argument('-I', '--no-inference', dest='no_inference', action='store_true',
                                    help='Disable type inference (and --locale, --date-format, --datetime-format) when parsing CSV input.')

    def main(self):
        """Convert CSV input to JSON or GeoJSON output."""
        if self.args.lat and not self.args.lon or self.args.lon and not self.args.lat:
            self.argparser.error('--lat and --lon must be specified together.')

        if self.args.crs and not (self.args.lat and self.args.lon):
            self.argparser.error('--crs can only be specified with --lat and --lon.')

        # Read input CSV
        table = agate.Table.from_csv(
            self.input_file,
            sniff_limit=self.args.sniff_limit,
            skip_lines=self.args.skip_lines,
            column_types=self.get_column_types(),
            **self.reader_kwargs
        )

        # Convert to JSON
        if self.args.lat and self.args.lon:
            # GeoJSON output
            lat_column = match_column_identifier(table.column_names, self.args.lat)
            lon_column = match_column_identifier(table.column_names, self.args.lon)

            features = []
            for row in table.rows:
                properties = OrderedDict()
                geometry = {
                    'type': 'Point',
                    'coordinates': [float(row[lon_column]), float(row[lat_column])]
                }

                for i, column in enumerate(table.column_names):
                    if column not in (lat_column, lon_column):
                        properties[column] = row[i]

                feature = {
                    'type': 'Feature',
                    'geometry': geometry,
                    'properties': properties
                }

                if self.args.key:
                    key_column = match_column_identifier(table.column_names, self.args.key)
                    feature['id'] = row[key_column]

                features.append(feature)

            geojson = {
                'type': 'FeatureCollection',
                'features': features
            }

            if self.args.crs:
                geojson['crs'] = {
                    'type': 'name',
                    'properties': {
                        'name': self.args.crs
                    }
                }

            json.dump(geojson, self.output_file, indent=self.args.indent, ensure_ascii=False)
        else:
            # Regular JSON output
            if self.args.key:
                # Keyed output
                key_column = match_column_identifier(table.column_names, self.args.key)
                keys = [row[key_column] for row in table.rows]
            
                if len(keys) != len(set(keys)):
                    raise ValueError('Key column contains duplicate values.')

                output = OrderedDict()
                for i, row in enumerate(table.rows):
                    d = OrderedDict()
                    for j, column in enumerate(table.column_names):
                        if column != key_column:
                            d[column] = row[j]
                    output[row[key_column]] = d
            else:
                # Array output
                if self.args.streamOutput:
                    for row in table.rows:
                        d = OrderedDict()
                        for j, column in enumerate(table.column_names):
                            d[column] = row[j]
                        json.dump(d, self.output_file, ensure_ascii=False)
                        self.output_file.write('\n')
                    return
                else:
                    output = []
                    for row in table.rows:
                        d = OrderedDict()
                        for j, column in enumerate(table.column_names):
                            d[column] = row[j]
                        output.append(d)

            json.dump(output, self.output_file, indent=self.args.indent, ensure_ascii=False)


def launch_new_instance():
    """TODO: Implement this function"""
    utility = CSVJSON()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
