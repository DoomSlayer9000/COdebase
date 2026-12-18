from osv import fields, osv, orm
from tools.translate import _
from lxml import etree
from openerp.addons.df_approval_committee.df_approval_committee import (
    register_approval_document,
    )
from openerp.addons.df_approval_committee.df_approval_document_sync import (
    df_approval_document_sync,
    )

register_approval_document('df.payment.order',
                           registry_func=lambda cr,
                                                uid,
                                                context=None:
                                    ('df.payment.order', _('Payment order')))


class df_payment_order_integration(df_approval_document_sync, osv.osv):
    _name = 'df.payment.order'
    _inherit = 'df.payment.order'

    _inherits = {'df.approval.committee.document': 'document_id'}

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        res = super(df_payment_order_integration, self).fields_view_get(cr,
                                                                        user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)
        if view_type == 'form' or view_type == 'tree':
            if 'nature' in context:
                doc = etree.XML(res['arch'])
                nodes_1 = doc.xpath("//button[@name='payment_order_approved']")
                nodes_2 = doc.xpath("//button[@name='payment_order_rejected']")
                if context['nature'] == 'debit':
                    for node in nodes_1:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                    for node in nodes_2:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                    res['arch'] = etree.tostring(doc)
        return res
    
    def _auto_end(self, cr, context=None):
        """ Create the foreign keys records for the given model.
            
            :param cr: database cursor
            :param context: (optional) context arguments, like lang, time zone
            """
        if context is None:
            context = {}
        context['module'] = "payment_order"
        super(df_payment_order_integration, self)._auto_end(cr, context=context)

    _columns = {
        'document_id': fields.many2one('df.approval.committee.document',
                                       'Document', ondelete='cascade',
                                       required=True),
        }

    _defaults = {
        'pending_state': 'pending',
        'document_type': _name,
        'date_field': 'emission_date'
        }

    def create(self, cr, uid, values, context=None):
        if context is None:
            context = {}
        id_new = super(df_payment_order_integration, self).create(cr, uid,
                                                              values, context)
        if 'nature' in context and id_new:
            if context['nature'] == 'credit':
                obj = self.browse(cr, uid, id_new, context=context)
                if obj.document_id:
                    obj.document_id.write({'pending_state': 'no approval'},
                                   context=context)
        return id_new

    def action_approve(self, cr, uid, ids, context=None):
        if context == None:
            context = {}
        context['nature'] = 'debit'
        return self.payment_order_approved(cr, uid, ids, context)

    def action_reject(self, cr, uid, ids, context=None):
        return self.payment_order_rejected(cr, uid, ids)

df_payment_order_integration()
