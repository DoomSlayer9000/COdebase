#-*- coding:utf-8 -*-
'''
Created on 13/12/2012

@author: DESOFT
'''

from osv import fields, osv
from tools.translate import _
from osv import orm


class df_payment_request_state_historic(osv.osv):
    """This class allow store the historical state
     of a payment request. """

    _name = 'df.finance.state.historic'
    _inherit = 'df.finance.state.historic'

    def _get_state(self, cr, uid, ids, field_name, args, context=None):
        """Return the state name."""

        if 'payment_request' in context:
            if context.get('payment_request'):
                result = {}
                PO_STATUS = [['draft', 'Request'],
                             ['open', 'Open'],
                             ['pending', 'Pending'],
                             ['approved', 'Approved'],
                             ['rejected', 'Rejected'],
                             ['discarded', 'Discarded'],
                             ['received', 'Received'],
                             ['pend_reconciled', 'Pending reconciled'],
                             ['paid', 'Paid']]
                for sts_hist in self.browse(cr, uid, ids, context=context):
                    for i in range(len(PO_STATUS)):
                        if PO_STATUS[i][0] == sts_hist.state_key:
                            state_name = _(PO_STATUS[i][1])
                            result[sts_hist.id] = _(state_name)
                            break
                return result
        else:
            return super(df_payment_request_state_historic, self).\
                        _get_state(cr, uid, ids, field_name, args, context)

    _columns = {
            'payment_request_id': fields.many2one('df.payment.request',
                                        'Payment request'),
            'state':
                    fields.function(_get_state, string='State Name',
                                    type='char', method=True, size=64),
                }

df_payment_request_state_historic()
