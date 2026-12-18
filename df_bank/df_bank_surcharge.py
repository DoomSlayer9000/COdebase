# -*- coding: utf-8 -*-

from osv import osv
from osv import fields
from tools.translate import _


class df_bank_surcharge(osv.osv):
#    """This is the basic model of bank surcharge."""
    """
    This is the basic model of bank surcharge.
    name = 'df.finance.document'
    inherit = 'df.finance.document'
    description = 'Bank Surcharge'
    
    This class allows you to define the sequences that will
    be used in Bank Surcharge.    
    amount_surcharge: type float,
    percent_surcharge: type float,
    status_bar: type selection,
    analytic_id: type many2one,
    """
    _name = 'df.finance.document'
    _inherit = 'df.finance.document'
    _description = 'Bank Surcharge'

    def _status_bar(self, cr, user, context=None):
        """ _status_bar.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param user: the current user’s ID for security checks,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            This function is for the state insectar confirmed in document surcharge."""
        if context is None:
            context = {}

        res = super(df_bank_surcharge, self)._status_bar(cr, user, context)

        if 'type' in context and context['type'] == 'surcharge':
            res.insert(1, ('confirmed', _('Confirmed')))

        return res

    _columns = {
        'amount_surcharge':
            fields.float('Amount of surcharge'),
        'percent_surcharge':
            fields.float('Percent Surcharge'),
        'applied_to_all':
            fields.boolean('Applied percent to all'),

        'status_bar': fields.selection(_status_bar, 'Status Bar'),
        'analytic_id': fields.many2one('account.analytic.account',
                                               'Analytic Account',
                                                help="Relation with the "
                                                " Analytic Account")
    }

    _defaults = {
                 'percent_surcharge': 0.00
                 }

    def function_calculate_percent_surchrge(self, cr, uid, ids, context=None):
        """ function_calculate_percent_surchrge.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: objets ids,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            Function to calculate the amount of the percentage of charge."""
        document_surcharge = self.browse(cr, uid, ids, context=context)[0]
        child_ids = document_surcharge.child_ids
        if child_ids:
            percent_surcharge = document_surcharge.percent_surcharge
            amount = document_surcharge.amount
            return self._function_calculate_percent_surchrge(cr, uid, ids,
                                                             child_ids,
                                                             percent_surcharge,
                                                             amount,
                                                             context=context)

    def _function_calculate_percent_surchrge(self, cr, uid, ids, child_ids,
                                              percent_surcharge,
                                             amount, context=None):
        """ _function_calculate_percent_surchrge.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: objets ids,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            Function to calculate the amount of the percentage of charge."""
        amount_sum = 0
        amount_surcharge = 0
        for tem in child_ids:
            if tem.state == 'bank_statement' or tem.state == 'processed':
                child_pool = self.pool.get('df.finance.document')
                child = self.browse(cr, uid, tem.id, context=context)
                amount_surcharge = child.amount * percent_surcharge / 100
                amount_sum += amount_surcharge
                child_pool.write(cr, uid, child.id, {'percent_surcharge':
                                                      percent_surcharge,
                                                      'amount_surcharge':
                                                      amount_surcharge})
                amount += amount_sum
        return  {'value': {'amount': amount_sum}}

    def create(self, cr, uid, vals, context=None):
        """ This Function save the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a create.
        
            redefining create of surcharge."""
        if context is None:
            context = {}
        if 'type' in context and context['type'] == 'surcharge':
            percent_surcharge = 0
            if 'percent_surcharge' in vals:
                percent_surcharge = vals['percent_surcharge']
                if percent_surcharge <= 0:
                    raise osv.except_osv(_("Warning"), _("The percentage of "
                                                         "surcharge must be"
                                                         " greater than zero"))
            child_ids = vals['child_ids'][0][2]
            if  len(child_ids) == 0:
                raise osv.except_osv(_("Warning"), _("You must associate at"
                                                     " least one reference "
                                                     "document"))
            else:
                if vals['analytic_id']:
                    document_referen = self.browse(cr, uid, child_ids,
                                                   context=context)
                    line_ids = self.calculate_surcharge_defaul(cr, uid,
                                                           document_referen,
                                                   vals['percent_surcharge'],
                                                     vals['analytic_id'],
                                                      context=context)

                    vals['line_ids'] = line_ids
                else:
                    document_referen = self.browse(cr, uid, child_ids,
                                                    context=context)
                    lines_ids = []
                    new_lines_ids = []
                    for child in document_referen:
                        for line_child in child.line_ids:
                            lines_ids.append(line_child)
                    if lines_ids:
                        for aux in lines_ids:
                            new_lines_ids.append(self.create_new_lines(cr, uid,
                                                           aux.analytic_id.id,
                                                           aux.amount,
                                                           percent_surcharge,
                                                           context=context))
                        lines = self.organize_analytic_acount(cr, uid, vals,
                                                              new_lines_ids,
                                                              context)
                        vals['line_ids'] = lines

        return super(df_bank_surcharge, self).create(cr, uid, vals,
                                                  context=context)

    def write(self, cr, uid, ids, vals, context=None):
        """ This Function write the model.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param context: context arguments, like lang, time zone
            @return: Returns a write.
        
            redefining write of surcharge."""
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        if ids != []:
            if 'child_ids' in vals:
                child_ids_objs = self.browse(cr, uid, ids)[0].child_ids
                child_ids = [child.id for child in child_ids_objs]
                child_ids_vals = vals['child_ids'][0][2]
                set_child_ids = set(child_ids)
                set_child_ids_vals = set(child_ids_vals)
                intersect_child_ids = \
                                set_child_ids.intersection(set_child_ids_vals)
                delete_child_ids = \
                            list(set_child_ids.difference(intersect_child_ids))
                pool_document = self.pool.get('df.finance.document')
                if delete_child_ids:
                    for aux in delete_child_ids:
                        pool_document.write(cr, uid, aux,
                                                {'percent_surcharge': 0,
                                                 'amount_surcharge': False},
                                                        context)
            if 'type' in context:
                if context['type'] == 'surcharge':
                    surcharge = self.browse(cr, uid, ids, context=context)[0]
                    if 'percent_surcharge' in vals:
                        percent_surcharge = vals['percent_surcharge']
                    else:
                        percent_surcharge = surcharge.percent_surcharge
                    analytic_id = False
                    if 'analytic_id' in vals:
                        analytic_id = vals['analytic_id']
                    elif surcharge.analytic_id:
                        analytic_id = surcharge.analytic_id.id
                    pool_lines = self.pool.get('df.finance.document.line')
                    if surcharge.type == 'surcharge':
                        chaild = []
                        if 'child_ids' in vals:
                            chaild = vals['child_ids'][0][2]
                        else:
                            for chaild_aux in surcharge.child_ids:
                                chaild.append(chaild_aux.id)

                        if  len(surcharge.child_ids) == 0:
                            raise osv.except_osv(_("Warning"),
                                                 _("You must associate at"
                                                   " least one reference "
                                                   "document"))
                        else:
                            if analytic_id:
                                document_referen = self.browse(cr, uid, chaild,
                                                               context=context)
                                amount_new = 0
                                for amount_aux in document_referen:
                                    amount_new = amount_new + amount_aux.amount
                                line_ids = self.calculate_surcharge_defaul(cr,
                                                       uid, document_referen,
                                                       percent_surcharge,
                                                       analytic_id,
                                                       context=context)

                                vals.update({'amount': amount_new * \
                                                    percent_surcharge / 100,
                                                    'line_ids': line_ids})
                                for delete in surcharge.line_ids:
                                    pool_lines.unlink(cr, uid, delete.id,
                                                      context)
                            else:
                                document_referen = self.browse(cr, uid, chaild,
                                                            context=context)
                                lines_ids = []
                                new_lines_ids = []
                                for child in document_referen:
                                    for line_child in child.line_ids:
                                        lines_ids.append(line_child)
                                amount_aux = 0
                                if lines_ids:
                                    for aux in lines_ids:
                                        new_lines_ids.append(
                                                 self.create_new_lines(cr, uid,
                                                           aux.analytic_id.id,
                                                           aux.amount,
                                                            percent_surcharge,
                                                            context=context))
                                        amount_aux = amount_aux + aux.amount
                                    lines = self.organize_analytic_acount(cr,
                                                              uid, vals,
                                                              new_lines_ids,
                                                              context=context)

                                    vals.update({'amount': amount_aux * \
                                                 percent_surcharge / 100,
                                                 'line_ids': lines})
                                for delete in surcharge.line_ids:
                                    pool_lines.unlink(cr, uid, delete.id,
                                                      context=context)
        return super(df_bank_surcharge, self).write(cr, uid, ids, vals,
                                                    context=context)

    def organize_analytic_acount(self, cr, uid, vals, list_acount,
                                 context=None):
        """ organize_analytic_acount.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param uid: the current user’s ID for security checks,
            @param vals: dictionary of vals,
            @param list_acount: list acount,
            @param context: context arguments, like lang, time zone
            @return: Returns a list_acount.
        
            
            organizes the ledger accounts."""
        list_aux = []
        list_analytic = []
        count_amount = 0
        if list_acount:
            for aux in list_acount:
                dic = aux[2]
                analityc = dic['analytic_id']
                amount = dic['amount']
                indicator_id = dic['indicator_id']
                concept_id = dic['concept_id']
                for aux1 in list_acount:
                    dic1 = aux1[2]
                    analityc1 = dic1['analytic_id']
                    amount1 = dic1['amount']
                    if analityc1 == analityc and self.get_analytic(cr, uid,
                                                           vals, list_analytic,
                                                   analityc, context) == False:
                        count_amount = count_amount + amount1
                list_analytic.append(analityc)
                var = [0, False, {'amount': count_amount,
                                       'indicator_id': indicator_id,
                                        'analytic_id': analityc,
                                        'concept_id': concept_id}]
                if list_aux == []:
                    list_aux.append(var)
                else:
                    for temp in list_aux:
                        temp_dic = temp[2]
                        if self.get_list_aux(cr, uid, vals, list_aux,
                                             analityc, context) == False:
                            list_aux.append(var)

        return list_aux

    def get_analytic(self, cr, uid, vals, list_analytic, analytic,
                     context=None):
        for aux in list_analytic:
            if aux == analytic:
                return True
        return False

    def get_list_aux(self, cr, uid, vals, list_aux, analytic, context=None):
        for aux in list_aux:
            temp = aux[2]
            if temp['analytic_id'] == analytic:
                return True
        return False

    def calculate_surcharge_defaul(self, cr, uid, document_referen,
                                   percent_surcharge, analytic_id,
                                   context=None):
        """ calculate_surcharge_defaul.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: objets ids,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            Function to calculate the amount of the percentage of charge."""
        document_category_pool = self.pool.get('df.finance.document.category')
        document_operation_pool = self.pool.get('df.concept')
        category_document_objs = document_category_pool.browse(cr, uid,
                                        document_category_pool.search(cr, uid,
                                                                        []),
                                                             context=context)
        operation = document_operation_pool.browse(cr, uid,
                                        document_operation_pool.search(cr, uid,
                                                                        []),
                                                            context=context)
        concept_id = False
        amount = 0
        for aux in category_document_objs:
            if aux.type == "surcharge":
                indicator_id = aux.indicator_id.id
        for child in document_referen:
            amount = amount + child.amount
        if indicator_id == False:
            raise osv.except_osv(_("Warning"), _("You must associate a"
                                             " financial indicator to the"
                                             " surcharge document category"))
        for operation_aux in operation:
            if operation_aux.indicator_id.id == indicator_id:
                concept_id = operation_aux.id
                break

        if percent_surcharge > 0:
            var = [[0, False, {'amount': amount * percent_surcharge / 100,
                                        'indicator_id': indicator_id,
                                         'analytic_id': analytic_id,
                                         'concept_id': concept_id}]]
        else:
            var = [[0, False, {'amount': 0,
                                        'indicator_id': indicator_id,
                                         'analytic_id': analytic_id,
                                         'concept_id': concept_id}]]
        return var

    def create_new_lines(self, cr, uid, analytic_id,
                         amount, percent_surcharge, context=None):
        """ create_new_lines.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: objets ids,
            @param amount: amount,
            @param analytic_id: account analytic id,
            @param percent_surcharge: percent surcharge,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            lines automatically creates document details charges."""
        document_category_pool = self.pool.get('df.finance.document.category')
        document_operation_pool = self.pool.get('df.concept')
        category_document_objs = document_category_pool.browse(cr, uid,
                                        document_category_pool.search(cr, uid,
                                                                        []),
                                                             context=context)
        operation = document_operation_pool.browse(cr, uid,
                                        document_operation_pool.search(cr, uid,
                                                                        []),
                                                            context=context)
        concept_id = False
        for aux in category_document_objs:
            if aux.type == "surcharge":
                if aux.indicator_id:
                    indicator_id = aux.indicator_id.id
                else:
                    raise osv.except_osv(_("Warning"), _("You must associate a"
                                             " financial indicator to the"
                                             " surcharge document category"))
        for operation_aux in operation:
            if operation_aux.indicator_id.id == indicator_id:
                concept_id = operation_aux.id
                break
        if percent_surcharge > 0:
            var = [0, False, {'amount': amount * percent_surcharge / 100,
                                        'indicator_id': indicator_id,
                                         'analytic_id': analytic_id,
                                         'concept_id': concept_id}]
        else:
            var = [0, False, {'amount': 0, 'indicator_id': indicator_id,
                                         'analytic_id': analytic_id,
                                         'concept_id': concept_id}]
        return var

    def onchange_indicator_operation(self, cr, uid, ids, indicator_id,
                                     concept_id, context=None):
        """ onchange_indicator_operation.
            @param self: the self object of class Python,
            @param cr: the current row, from the database cursor,
            @param ids: objets ids,
            @param indicator_id: indicator id,
            @param concept_id: concept id,
            @param context: context arguments, like lang, time zone
            @return: Returns a dictionary.
        
            changes in the operation indicadir."""
        document_line_pool = self.pool.get('df.finance.document.line')
        return document_line_pool.onchange_indicator_operation(cr, uid, ids,
                                                               indicator_id,
                                                               concept_id,
                                                               context=context)


df_bank_surcharge()
