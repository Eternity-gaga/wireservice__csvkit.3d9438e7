#!/usr/bin/env python

try:
    from collections import OrderedDict
    import json
except ImportError:
    from ordereddict import OrderedDict
    import simplejson as json

import agate
import six


def geojson2csv(f, key=None, **kwargs):
    """
    Convert a GeoJSON document into CSV format.
    """
    data = json.load(f)
    
    if data.get('type') != 'FeatureCollection':
        raise ValueError('Expected GeoJSON FeatureCollection')
    
    features = data.get('features', [])
    
    if not features:
        return agate.Table([])
    
    # Get all property keys from first feature
    first_props = features[0].get('properties', {})
    all_keys = set(first_props.keys())
    
    # If key is specified, use only that key
    if key is not None:
        if key not in first_props:
            raise ValueError('Specified key not found in GeoJSON properties')
        all_keys = [key]
    else:
        all_keys = sorted(all_keys)
    
    # Prepare rows
    rows = []
    for feature in features:
        props = feature.get('properties', {})
        row = OrderedDict()
        
        for k in all_keys:
            row[k] = props.get(k)
        
        rows.append(row)
    
    # Create agate table
    column_types = []
    for k in all_keys:
        column_types.append(agate.Text())
    
    return agate.Table(rows, column_names=all_keys, column_types=column_types, **kwargs)
