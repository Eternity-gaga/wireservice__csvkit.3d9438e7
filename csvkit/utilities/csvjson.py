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
        self.argparser.add_argument('--indent', dest='indent', type=int,
                                  help='Indent the output JSON this many spaces. Disabled by default.')
        self.argparser.add_argument('--key', dest='key',
                                  help='Output JSON as an object keyed by a given column, rather than an array.')
        self.argparser.add_argument('--lat', dest='lat',
                                  help='A column index or name containing a latitude. Output will be GeoJSON.')
        self.argparser.add_argument('--lon', dest='lon',
                                  help='A column index or name containing a longitude. Output will be GeoJSON.')
        self.argparser.add_argument('--crs', dest='crs', default='EPSG:4326',
                                  help='The coordinate reference system to use with GeoJSON output. Defaults to EPSG:4326.')

    def main(self):
        if self.args.lat or self.args.lon:
            if not (self.args.lat and self.args.lon):
                self.argparser.error('Both --lat and --lon must be specified for GeoJSON output.')

        table = agate.Table.from_csv(self.input_file, **self.reader_kwargs)

        if self.args.lat and self.args.lon:
            lat_column = match_column_identifier(table.column_names, self.args.lat, self.args.zero_based)
            lon_column = match_column_identifier(table.column_names, self.args.lon, self.args.zero_based)

            features = []

            for row in table.rows:
                properties = OrderedDict()

                for i, column in enumerate(table.column_names):
                    if i == lat_column or i == lon_column:
                        continue

                    properties[column] = row[i]

                geometry = {
                    'type': 'Point',
                    'coordinates': [row[lon_column], row[lat_column]]
                }

                features.append({
                    'type': 'Feature',
                    'geometry': geometry,
                    'properties': properties
                })

            output = {
                'type': 'FeatureCollection',
                'crs': {
                    'type': 'name',
                    'properties': {
                        'name': self.args.crs
                    }
                },
                'features': features
            }
        elif self.args.key:
            key_column = match_column_identifier(table.column_names, self.args.key, self.args.zero_based)
            output = OrderedDict()

            for row in table.rows:
                key = row[key_column]
                output[key] = OrderedDict()

                for i, column in enumerate(table.column_names):
                    if i == key_column:
                        continue

                    output[key][column] = row[i]
        else:
            output = []

            for row in table.rows:
                item = OrderedDict()

                for i, column in enumerate(table.column_names):
                    item[column] = row[i]

                output.append(item)

        if six.PY2:
            self.output_file.write(json.dumps(output, indent=self.args.indent, ensure_ascii=False).encode('utf-8'))
        else:
            self.output_file.write(json.dumps(output, indent=self.args.indent, ensure_ascii=False))

        self.output_file.write('\n')


def launch_new_instance():
    """TODO: Implement this function"""
    utility = CSVJSON()
    utility.run()


if __name__ == '__main__':
    launch_new_instance()
