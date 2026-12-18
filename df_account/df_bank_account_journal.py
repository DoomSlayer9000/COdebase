# -*- coding: utf-8 -*-

from tools.translate import _
from osv import osv
from lxml import etree


class res_partner_bank(osv.osv):
    """
    Class purpose:
        - Solution accounting class is a Nomenclature of Bank Account of the Company 'Desoft',
          by extension class that inherits from the class of original bills 'OpenERP'.

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Bank Account of OpenERP.

    Inherited model:
        - res.partner.bank

    Model Fields:
        - none

    Restrictions:
        - none

    Related Views:
        - view_partner_bank_form_inherit_inherit: {type : (form), inherit_id : (account.view_partner_bank_form_inherit), redefinition_type: (replace) }

        - df_bank_account_form_view_inherit: {type : (form), inherit_id : (base.view_partner_bank_form), redefinition_type: (attributes) }

    """
    _name = 'res.partner.bank'
    _inherit = 'res.partner.bank'

    def onchange_partner_id(self, cr, uid, ids, partner_id, context=None):
        '''
        Function onchange_partner_id: This function runs each time the parent_id is changed prior. 
                                      The same save the journal in selected parent.

        @pararm partner_id: Partner Select

        @return: Returns a dict that contains the values of the model.
                 type: dict
        '''
        if context is None:
            context = {}
        res = {}
        if partner_id:
            partner_obj = self.pool.get('res.partner').browse(cr, uid,
                                                  partner_id, context=context)
            if partner_obj.company_id.parent_id:
                idss = self.search(cr, uid,
                                  ['|', ('partner_id', '=', partner_id),
                                   ('partner_id', '=',
                                partner_obj.company_id.parent_id.partner_id.id),
                                   ('journal_id', '!=', False)],
                                  context=context)
            else:
                idss = self.search(cr, uid,
                                  [('partner_id', '=', partner_id),
                                   ('journal_id', '!=', False)],
                                  context=context)

            journal_ids = []
            for obj in self.browse(cr, uid, idss, context=context):
                journal_ids.append(obj.journal_id.id)
            journal_id = self.pool.get('account.journal').search(cr, uid,
                              [('type', '=', 'bank'),
                               ('id', 'not in', journal_ids),
                               ('default_credit_account_id', '!=', False),
                               ('default_debit_account_id', '!=', False)],
                              context=context)
            if len(journal_id):
                res['journal_id'] = journal_id[0]
            return {'value': res}
        return {}

    def onchange_journal_id(self, cr, uid, ids, journal_id, context=None):
        '''
        Function onchange_journal_id: This function runs each time the journal_id is changed prior. 
                                      The same save the journal in None if is bank type.

        @pararm partner_id: Partner Select

        @return: Returns a dict that contains the values of the model.
                 type: dict
        '''
        res = {}
        if context is None:
            context = {}
        if journal_id:
            journal = self.pool.get('account.journal').browse(cr, uid,
                                                  journal_id, context=context)
            if journal.type != 'bank' or \
                            not journal.default_credit_account_id or \
                                        not journal.default_debit_account_id:
                res['journal_id'] = None
        return {'value': res}

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
		
        if context is None:
            context = {}
        result = super(res_partner_bank, self).fields_view_get(cr, uid,
                                                               view_id,
                                                              view_type,
                                                              context=context,
                                                              toolbar=toolbar,
                                                              submenu=submenu)
        '''
        Function fields_view_get: This function is responsible for creating the 
                                  view for res.partner.bank.
        @pararm view_id: Model View.
        @pararm view_type: Model Type View.
        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        if view_type == 'form':
            doc = etree.XML(result['arch'])
            node = doc.xpath("//field[@name='journal_id']")
            if len(node):
                node = node[0]
                user = self.pool.get('res.users').browse(cr, uid, uid,
                                                         context=context)
                idss = self.pool.get('res.partner.bank').search(cr, uid,
                              [('partner_id', '=',
                                user.company_id.partner_id.id),
                               ('journal_id', '!=', False)],
                              context=context)

                journal_ids = []
                for obj in self.pool.get('res.partner.bank').browse(cr, uid,
                                                        idss, context=context):
                    journal_ids.append(obj.journal_id.id)
                if len(journal_ids):
                    node.set('domain',
                     str([('type', '=', 'bank'),
                          ('id', 'not in', journal_ids),
						  ('default_credit_account_id', '!=', False),
						  ('default_credit_account_id', '!=', False)
						  ]))
                else:
                    node.set('domain', str([('type', '=', 'bank'),
					('default_credit_account_id', '!=', False),
					('default_credit_account_id', '!=', False)]))
#                if 'companies' in context and context['companies']:
#                    node.set('attrs', "{'required': [('company_id', '!=', False), ('partner_id','!=', False)]}")
            result['arch'] = etree.tostring(doc)
        return result

res_partner_bank()
