from tools.translate import _

def get_selection_desc(brecord, selection_column_name):
    """
        Returns the description of a selection field instead of the key value..

        @param brecord: A database cursor
        @param selection_column_name: ID of the user currently logged in

        @return: Returns Return the description field of the record
    """   
    value = brecord._data[brecord.id].get(selection_column_name, '')
    if value != '':
        selection_column = brecord._all_columns.get(selection_column_name, False)
        if selection_column and hasattr(selection_column.column, 'selection'):
            value = dict(selection_column.column.selection).get(value,'')
    return value