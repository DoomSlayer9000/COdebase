'''
Created on Jun 19, 2013

@author: adre
'''


def upper_name(name):
    upper_name = name
    if name:
        upper_name = name.upper()
    return upper_name


def upper_first_word(name):
    first_word = name
    if name:
        first_word = name[0].upper() + name[1:]
    return first_word


def _check_unique_insesitive(self, cr, uid, ids, context=None):
    sr_ids = self.search(cr, uid, [], context=context)
    lst = [x.name.lower()
           for x in self.browse(cr, uid, sr_ids, context=context)
            if x.name and x.id not in ids]
    for self_obj in self.browse(cr, uid, ids, context=context):
        if self_obj.name and self_obj.name.lower() in lst:
            return False
    return True
