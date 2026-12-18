# -*- coding: utf-8 -*-
from osv import osv, fields

RECONCILE_STATE = {
    'check': 'confirmed',
    }


class df_finance_state_historic(osv.osv):
    _inherit = "df.finance.state.historic"

    def _allow_reconciliation(self, cr, uid, ids, name=None, args=None,
                              context=None):
        if not ids:
            return False
        if isinstance(ids, (int, long)):
            select = [ids]
        else:
            select = ids
        res = {}
        historic_obj = self.pool.get('df.finance.state.historic')
        document = {}
        for h in historic_obj.browse(cr, uid, select, context=context):
            # skip this if already checked that document
            if h.finance_document_id.id in document:
                if document[h.finance_document_id.id]['historic_id'] == h.id:
                    # already marked, see below for specific treatment
                    continue
                else:
                    # not valid if not is the last history
                    res[h.id] = False
            if not h.finance_document_id.id in document:
                # get the las history of the document
                historic_id = historic_obj.search(cr, uid, [
                    ('finance_document_id', '=', h.finance_document_id.id),
                    ], order='state_date desc', limit=1)
                historic_id = historic_id and historic_id[0] or None
                # if is the last mark for go through
                if historic_id and historic_id == h.id:
                    data = historic_obj.read(cr, uid, historic_id, [
                        'finance_document_id',
                        'state_key',
                        ], context=context)
                    document[data['finance_document_id'][0]] = {
                        'state': data['state_key'],
                        'historic_id': data['id']
                        }
                else:
                    # not valid if not is the last history
                    res[h.id] = False
        # treatment of marked history
        for d in self.pool.get('df.finance.document').browse(
                cr, uid, document.keys(), context=context):
            res[document[d.id]['historic_id']] = \
                RECONCILE_STATE[d.type] == document[d.id]['state']

        if isinstance(ids, (int, long)):
            return res[ids]
        return res

    def _allow_reconciliation_search(self, cr, uid, obj, name, args,
                                     context=None):
        """return a list with the historic state that criterias
           true or false if the historic stat is valid or not
        """
        ids = self._allow_reconciliation(
                                    cr, uid,
                                    self.search(cr, uid, [], context=context),
                                    name, args, context=context)
        left, operator, value = args[0]
        if operator == '=': operator = '=='
        result = [h_id for h_id, is_valid in ids.iteritems()
                            if isinstance(operator, (str, unicode)) and
                                operator in ['==', '!=', '<>'] and
                                isinstance(value, bool) and
                                eval('is_valid %s value' % (operator))] or []
        return [('id', 'in', result)]

    _columns = {
        'allow_reconciliation': fields.function(
                _allow_reconciliation,
                fnct_search=_allow_reconciliation_search,
                type='boolean',
                string='Allow Reconciliation',
                help='''Specify if this history permit reconciliation'''),
        }

df_finance_state_historic()
