# -*- coding: utf-8 -*-

import re
from osv import fields, osv
from tools.translate import _
from df_constant import INDICATOR_TYPE


class df_indicator_indicator(osv.osv):

    """
    Class for Indicators model.

    Indicators are used in Budget and other areas such as:
        * Procurement
        * Sales
        * Purchasing
        * Finance
        * Invoicing
        * Payroll
        * Accounting.

    :param type: Select the type of indicator. Normal: The indicator is leaf,
                 can not have children and can be associated with products and
                 planned in the budget. View: The indicator is not leaf and can
                not be associated with products. Have children associated.
                Allowed values: [('view','View'), ('normal','Normal')]
    :type type: selection

    :param parent_id: Indicator parent.
                      Allowed values: [('type','=','view')]
    :type parent_id: many2one(df.indicator)

    :param parent_left: Parent Left.
    :type parent_left: integer

    :param parent_right: Parent Right.
    :type parent_right: integer

    :param code: Indicator code: Must be numeric and generally formed from
                parent indicator code.
                Allowed values: Numeric characters
    :type code: char

    :param name: Indicator name.
    :type name: char

    :param income: True if the indicator is income else False.
                  Allowed values: True or False.
    :type income: boolean

    :param outcome: True if the indicator is outcome else False.
                   Allowed values: True or False.
    :type outcome: boolean

    :param description: Description of the indicator.
    :type description: text

    :param child_ids: Child indicators.
    :type child_ids: one2many

    :param complete_name: Hierarchical name of indicators. The hierarchical
                         name of an indicator is composed of the concatenation
                         of the name of the indicators are above him in the
                         hierarchy plus his name.
    :type complete_name: function: char

    :param level: Get the level of the indicator in the tree. The root of the
                 tree has level 1.
    :type level: function: char

    :param is_associated_products: Indicates when the indicator is associated
                                 to products.
    :type is_associated_products: function: boolean

    :param active: If the active field is set to False, it will allow you to
                  hide the indicator without removing it.
                  Allowed values: True or False
    :type active: boolean

    :param income_product_ids: Products associated to indicator, if the
                              indicator is income.
    :type income_product_ids: one2many

    :param outcome_product_ids: Products associated to indicator, if the
                               indicator is outcome.
    :type outcome_product_ids: one2many


    Restrictions:
      Model:
        _check_code: Constraint in the model to validate that the code is a
                    numeric string.
        osv.osv._check_recursion: Constraint in the model to validate that
               there is not a recursive relationship in the tree of indicators.

      Data base:
        df_indicator_code_uniq: Constraint in data base to validate that
        the code of indicators is unique.

    Related views:
      View:
        Name: df.indicator.form.view
        Type: form
        Redefines:
        Type redefinition:
      View:
        Name: df.indicator.tree.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.indicator.tree.detail.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.indicator.tree.tree.view
        Type: tree
        Redefines:
        Type redefinition:
      View:
        Name: df.indicator.search.view
        Type: search
        Redefines:
        Type redefinition:

    """

    _name = "df.indicator"
    _description = "Indicator"

    def name_search(self, cr, uid, name, args=None, operator='ilike', \
                                      context=None, limit=80):
        """
        Overwrite of name_search method of BaseModel.

        To make searchs of indicators by code and by name. Used to provide
        completion for to-many relationships. Obtain a hierarchical
        representation of the name of the indicator.

        Please see the description of the :py:meth:`~BaseModel.name_search`.

        """
        if args is None:
            args = []
        if context is None:
            context = {}
        ids = []
        if name:
            ids = self.search(cr, uid, [('code', 'ilike', name)] + args, \
                              limit=limit)
        if not ids:
            ids = self.search(cr, uid, [('name', operator, name)] + args, \
                                      limit=limit)
        return self.name_get(cr, uid, ids, context=context)

    def name_get(self, cr, uid, ids, context=None):
        """
        Overwrite of name_get method of BaseModel.

        To obtain a hierarchical representation of the name of the indicator.

        Please see the description of the :py:meth:`~BaseModel.name_get`.

        """
        if context is None:
            context = {}
        if not len(ids):
            return []
        reads = self.read(cr, uid, ids, ['name', 'parent_id'], context=context)
        res = []
        for record in reads:
            name = record['name']
            if record['parent_id']:
                name = record['parent_id'][1] + ' / ' + name
            res.append((record['id'], name))
        return res

    def _function_indicator_name_get(self, cr, uid, ids, field_name, arg, \
                                      context=None):
        """
        Get the hierarchical name of indicators.

        The hierarchical name of an indicator is composed of the concatenation
        of the name of the indicators are above him in the hierarchy plus his
        name.
        For example in the following tree structure:
        Incomes
        -- Sales
        ---- Development
        The name of indicator is: Incomes / Sales / Development

        :param ids: List of id of indicators for get his hierarchical name.
        :type ids: List of integers

        :param field_name: Name of field of function type that uses the
                          function to be calculated.
        :type field_name: char

        :param arg: Arguments send from the field to the function.
        :type arg: List

        :return: Dictionary with the identifiers(ids) of the indicators
                and for each one his hierarchical name. The structure is
                the following:
                {1: 'Income / Sale / Development'
                 2: ...}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        res = self.name_get(cr, uid, ids, context=context)
        return dict(res)

    def _function_indicator_level(self, cr, uid, ids, field_name, arg, \
                                      context=None):
        """
        Get the level of the indicator in the tree.

        The root of the tree has level 1.

        :param ids: List of id of indicators for get his level.
        :type ids: List of integers

        :param field_name: Name of field of function type that uses the
                          function to be calculated.
        :type field_name: char

        :param arg: Arguments send from the field to the function.
        :type arg: List

        :return: Dictionary with the identifiers(ids) of the indicators
                and for each one his level. The structure is the following:
                {25: '1'
                 26: '2'}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        if not len(ids):
            return []
        reads = self.read(cr, uid, ids, ['parent_id'], context=context)
        res = []
        for record in reads:
            level = 1
            parent_id = record['parent_id']
            if parent_id:
                parent_level = self.browse(cr, uid, parent_id[0], \
                                      context).level
                level = int(parent_level) + 1
            res.append((record['id'], str(level)))
        return dict(res)

    def _function_is_associated_products(self, cr, uid, ids, field_name, arg, \
                                      context=None):
        """
        To determine if an indicator is associated with product.

        :param ids: List of ids of indicators.
        :type ids: List of integers

        :param field_name: Name of field of function type that uses the
                          function to be calculated.
        :type field_name: char

        :param arg: Arguments send from the field to the function.
        :type arg: List

        :return: Dictionary with the identifiers(ids) of the indicators
                and for each one True if is associated to products else False.
                The structure is the following:
                {25: True
                 26: False}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        if not len(ids):
            return []
        reads = self.read(cr, uid, ids, ['income_product_ids',\
                                      'outcome_product_ids'], context=context)
        res = []
        for record in reads:
            is_associated_products = False
            if len(record['income_product_ids']) > 0 or \
                                      len(record['outcome_product_ids']) > 0:
                is_associated_products = True
            res.append((record['id'], is_associated_products))
        return dict(res)

    def get_child_of(self, cr, uid, parent):
        """
        Get the descendants of the parent indicator.

        :param parent: Id of parent indicator.
        :type parent: integer

        :return: List with identifiers(ids) of descendants of parent indicator.
        :rtype: List of integers

        """
        childs = self.search(cr, uid, [('id', 'child_of', parent), \
                                      ('id', '!=', parent)])
        return childs

    def get_normal_child_of(self, cr, uid, parent):
        """
        Get descendants indicators of normal type of the parent indicator.

        :param parent: Id of parent indicator.
        :type parent: integer

        :return: List with identifiers(ids) of descendants indicators of
                normal type.
        :rtype: List of integers

        """
        childs = self.search(cr, uid, [('id', 'child_of', parent),\
                                     ('type', '=', 'normal')])
        return childs

    def get_parents_of(self, cr, uid, indicator_id, context=None):
        """
        Get the parents of the indicator.

        The parents are the ascendancy of the indicator.

        :param indicator_id: id of indicator to get parents.
        :type indicator_id: integer

        :return: List with identifiers(ids) of parents indicators.
        :rtype: List of integers

        """
        if context is None:
            context = {}
        parents_list = []
        parent = True
        while parent:
            parent_id = self.browse(cr, uid, indicator_id, context).\
                                      parent_id.id
            if parent_id:
                parents_list.append(parent_id)
                parent = True
                indicator_id = parent_id
            else:
                parent = False
        return parents_list

    def onchange_parent(self, cr, uid, ids, parent_id, context=None):
        """
        Method that is executed when select the parent indicator.

        The code of indicator is formed from code of parent. The values of
        fields income and outcome must be the same of parent.

        :param ids: List of ids of indicators.
        :type ids: List of integers

        :param parent_id: parent indicator id.
        :type parent_id: integer

        :return: Dictionary with the values ​​of fields code, income, outcome
                to the view.
                {'value': {'code': '2301',
                           'income': True,
                           'outcome': False}
        :rtype: dictionary

        """
        if context is None:
            context = {}
        codigo = ''
        income = False
        outcome = False

        if parent_id:   # income and outcome take the same value of the parent
            indfin = self.pool.get('df.indicator').browse(cr, uid, parent_id, \
                                                          context=context)
            codigo = indfin.code
            income = indfin.income
            outcome = indfin.outcome
        result = {'value': {'code': codigo,
                            'income': income,
                            'outcome': outcome}
        }
        return result

    def create(self, cr, uid, values, context=None):
        """
        Overwrite of crete method of BaseModel.

        To allow that the indicator created get the values for the fields
        income and outcome from the parent.

        Please see the description of the :py:meth:`~BaseModel.create`.

        """
        if context is None:
            context = {}

        parentid = values['parent_id']
        if parentid:  # income and outcome take the same value of the parent
            parent = self.pool.get('df.indicator').browse(cr, uid, \
                                  parentid, context=context)
            if parent.income:
                values['income'] = parent.income
            if parent.outcome:
                values['outcome'] = parent.outcome

        return super(df_indicator_indicator, self).create(cr, uid, values, \
                                      context)

    def write(self, cr, uid, ids, values, context=None):
        """
        Overwrite of write method of BaseModel.

        Please see the description of the :py:meth:`~BaseModel.write`.

        """
        if context is None:
            context = {}

        if context.get('redefined', True):
            # get the indicator indicator that is being updated
            ind_actualize = self.pool.get('df.indicator').browse(cr, uid, \
                                      ids[0], context=context)

            if values.get('type'):
                types = values.get('type')
            else:
                types = ind_actualize.type

            if values.get('parent_id', False):
                parent_id = values.get('parent_id')
            else:
                parent_id = ind_actualize.parent_id.id

            if types == 'normal':
                if parent_id:
                    parent_ind = self.pool.get('df.indicator').\
                                    browse(cr, uid, parent_id, context=context)
                    values['income'] = parent_ind.income
                    values['outcome'] = parent_ind.outcome
            else:
                if values.has_key('income'):
                    values['outcome'] = False if values['income'] else True
                elif values.has_key('outcome'):
                    values['income'] = False if values['outcome'] else True
                else:
                    values['outcome'] = ind_actualize.outcome
                    values['income'] = ind_actualize.income

                # if type = view cant not have products asociated
                values['income_product_ids'] = [[6, False, []]]
                values['outcome_product_ids'] = [[6, False, []]]

            res = super(df_indicator_indicator, self).write(cr, uid, ids, \
                                                               values, context)

            # Update parents: if activated an indicator that was inactive
            if not ind_actualize.active and values.get('active', False):
                parents_ids = self.get_parents_of(cr, uid, ids[0], context)
                context['redefined'] = False
                for ind_id in parents_ids:
                    self.write(cr, uid, ind_id, {'active': True}, context)

            # Update childs: income,outcome
            # if active = False, inactivate the childs indicators
            # childs_ids = self.search(cr, uid, [('parent_id','=',ids[0])])
            childs_ids = self.get_child_of(cr, uid, ids[0])
            values_update = {'income': values.get('income'),
                             'outcome': values.get('outcome')
            }
            if values.get('active', True) == False:
                values_update['active'] = False
            context['redefined'] = False
            for ind_id in childs_ids:
                self.write(cr, uid, ind_id, values_update, context)

        else:
            res = super(df_indicator_indicator, self).write(cr, uid, ids, \
                                                               values, context)
        return res

    def search(self, cr, uid, args=None, offset=0, limit=None, \
                                      order=None, context=None, count=False):
        """
        Overwrite of search method of BaseModel.

        Please see the description of the :py:meth:`~BaseModel.search`.

        """
        if args is None:
            args = []
        if context is None:
            context = {}

        return super(df_indicator_indicator, self).search(cr, uid, args, \
                                      offset, limit, order, context, count)

    def unlink(self, cr, uid, ids, context=None):
        """
        Overwrite of unlink method.

        To validate that not remove an indicator that is associated to
        products.

        Please see the description of the :py:meth:`~BaseModel.unlink`.
        """
        tot = self.pool.get('product.product').search_count(cr, uid, \
                                ['|', ('income_indicator_id', 'in', ids), \
                                 ('outcome_indicator_id', 'in', ids)], context)
        if tot > 0:
            raise osv.except_osv(_('Invalid Action'), \
                        _('Indicator cannot be deleted, is used in products'))
        res = super(df_indicator_indicator, self).unlink(cr, uid, ids, context)
        return res

    def onchange_type(self, cr, uid, ids, ind_type, context=None):
        """
        Method that is executed when select the type of indicator.

        If the indicator has associated children can not be normal type.

        :param ids: List of ids of indicators.
        :type ids: List of integers

        :param ind_type: Indicator type.
        :type ind_type: char

        :return: Dictionary with the value ​​of field type and warning
                message to the view if type is 'normal'. Else dictionary
                with the values of fields income_product_ids and
                outcome_product_ids to None.
        :rtype: dictionary

        """
        if context is None:
            context = {}
        result = None
        if len(ids) > 0 and ind_type == 'normal':
            indicator = self.browse(cr, uid, ids[0], context)
            if indicator.child_ids:  # has children can not be normal type
                result = {'warning': {'title': _('Invalid Action'),
                                      'message': _('The indicator can not be'\
                                                 ' of type \"Normal\": have'\
                                                 ' children indicators')},
                          'value': {'type': 'view'}
                }
        else:  # if type = view products can not be associated
            result = {'value': {'income_product_ids': None,
                                'outcome_product_ids': None}}
        return result

    def _check_code(self, cr, uid, ids, context=None):
        """
        Check if the code is numeric. Is a constraint method.

        :param ids: List of indicators ids.
        :type ids: List of integers

        :return: True if the code is numeric, else False
        :rtype: boolean

        """
        for indicator in self.browse(cr, uid, ids):
            if indicator.code:
                if re.match("^[0-9]+$", indicator.code) == None:
                    return False
        return True

    def _check_indicator_recursion(self, cr, uid, ids, context=None, \
                                      parent=None):
        """
        Check that there is not a recursive relationship in indicators.
        Is a constraint method.

        :param ids: List of indicators ids.
        :type ids: List of integers

        :return: True if the operation can proceed safely, or False if an
                infinite loop is detected.
        :rtype: boolean

        """
        return super(df_indicator_indicator, self)._check_recursion(cr, uid, \
                                      ids, context=context, parent=parent)

    def _check_income_outcome(self, cr, uid, ids, context=None):
        """
        Check that the indicator is income or outcome. Is a constraint method.

        :param ids: List of indicators ids.
        :type ids: List of integers

        :return: True if indicator is income or outcome, else False.
        :rtype: boolean

        """
        for indicator in self.browse(cr, uid, ids):
            if not indicator.income and not indicator.outcome:
                return False
        return True

    _columns = {
        'income_product_ids': fields.one2many('product.product', \
                                      'income_indicator_id', 'Products'),
        'outcome_product_ids': fields.one2many('product.product', \
                                      'outcome_indicator_id', 'Products'),
        'type': fields.selection(INDICATOR_TYPE, 'Type', required=True, \
                        help='Normal: The indicator is leaf, can not have'\
                        ' children and can be associated with products and'\
                        ' planned in the budget. View: The indicator is not'\
                        ' leaf and can not be associated with products. Have'\
                        ' children associated.'),
        'parent_id': fields.many2one('df.indicator', 'Parent', select=True, \
                        ondelete='cascade', help='Indicator parent'),
        'parent_left': fields.integer('Parent Left', select=1),
        'parent_right': fields.integer('Parent Right', select=1),
        'code': fields.char('Code', size=64, required=True, \
                        help='Indicator code: Must be numeric and generally '\
                        'formed from parent indicator code', select=True),
        'name': fields.char('Name', size=255, required=True, \
                        help='Indicator name', select=True),
        'income': fields.boolean('Income', required=True, \
                        help='Select whether the indicator is income'),
        'outcome': fields.boolean('Outcome', required=True, \
                        help='Select whether the indicator is outcome'),
        'description': fields.text('Description'),
        'child_ids': fields.one2many('df.indicator', 'parent_id', \
                        'Child indicators'),
        'complete_name': fields.function(_function_indicator_name_get, \
                        method=True, type="char", string="Name"),
        'level': fields.function(_function_indicator_level, \
                        method=True, store=True, type="char", string="Level"),
        'is_associated_products': fields.\
                      function(_function_is_associated_products, method=True, \
                      type="boolean", string="Is associated products"),
        'active': fields.boolean('Active', help='If the active field is set '\
                        'to False, it will allow you to hide the indicator '\
                        'without removing it.'),
        'company_id': fields.many2one('res.company', 'Company',\
                                 select=True, readonly=True, \
                                 required=True, help='Company'),
    }

    _order = 'parent_left'
    _parent_order = 'code desc'
    _parent_store = True
    _sql_constraints = [('df_indicator_code_company_id_uniq', \
                        'unique (code,company_id)', \
                        'The indicator code must be unique per company.')]
    _constraints = [(_check_code, "The code must be numeric", [_('Code')]),\
          (osv.osv._check_recursion, "Recursive relation", ['parent_id']),\
          (_check_income_outcome, "The indicator should be income or outcome",\
                                      [_('Income/Outcome')])]
    _defaults = {
        'active': True,
        'type': lambda *a: 'view',
        'company_id': lambda s, cr, uid, c: s.pool.get('res.company').\
                      _company_default_get(cr, uid, 'df.indicator', context=c)
    }

#----------------------------------------------------------
# Extended Product
#----------------------------------------------------------


class product_product(osv.osv):

    """
    Inheritance of model product.product from df_indicator module

    This Inheritance is for to add possibility of associate indicators to
    products.

    :param income_indicator_id: Select income indicator. Concept representing
                               a monetary income.
                               Allowed values: [('income','=',True),
                                                ('type','=','normal')]
    :type income_indicator_id: many2one(df.indicator)

    :param outcome_indicator_id: Select outcome indicator. Concept representing
                                a monetary expense.
                                Allowed values: [('outcome','=',True),
                                                 ('type','=','normal')]
    :type outcome_indicator_id: many2one(df.indicator)

    Related views:
      View:
        Name: df.indicator.product.normal.form.inherit.view
        Type: form
        Redefines: product.normal.form.view in product module
        Type redefinition: Add

    """

    _name = 'product.product'
    _inherit = 'product.product'

    def onchange_income_indicator(self, cr, uid, ids, ind, context=None):
        """
        Check that the indicator is income and the type is normal.

        Method that is executed when select income_indicator_id.

        :param ids: List of products ids.
        :type ids: List of integers

        :param ind: indicator id.
        :type ind: integer

        :return: Dictionary with the value ​​of field income_indicator_id
                to '' and warning message to the view if type is 'view'
                or outcome is True.
        :rtype: dictionary

        """
        if context is None:
            context = {}
        result = None
        if ind:
            indicator = self.pool.get('df.indicator').\
                                                  browse(cr, uid, ind, context)
            if indicator.type == 'view' or indicator.outcome:
                result = {'warning': {'title': _('Invalid Action'),
                                      'message': _('Indicator invalid, should'\
                                      ' be Income and the type \"Normal\"')},
                          'value': {'income_indicator_id': ''}
                }
        return result

    def onchange_outcome_indicator(self, cr, uid, ids, ind, context=None):
        """
        Check that the indicator is income and the type is normal.

        Method that is executed when select outcome_indicator_id.

        :param ids: List of products ids.
        :type ids: List of integers

        :return: Dictionary with the value ​​of field outcome_indicator_id
                to '' and warning message to the view if type is 'view'
                or income is True.
        :rtype: dictionary

        """
        if context is None:
            context = {}
        result = None
        if ind:
            indicator = self.pool.get('df.indicator').\
                                                  browse(cr, uid, ind, context)
            if indicator.type == 'view' or indicator.income:
                result = {'warning': {'title': _('Invalid Action'),
                                      'message': _('Indicator invalid, should'\
                                      ' be Outcome and the type \"Normal\"')},
                          'value': {'outcome_indicator_id': ''}
                }
        return result

    _columns = {
        'income_indicator_id': fields.many2one('df.indicator', \
                    'Income indicator', help='Concept representing a '\
                    'monetary income', \
                    domain="[('income','=',True),('type','=','normal')]"),
        'outcome_indicator_id': fields.many2one('df.indicator', \
                    'Outcome indicator', help='Concept representing a '\
                    'monetary expense', \
                    domain="[('outcome','=',True),('type','=','normal')]"),
    }

    def _search(self, cr, user, args, offset=0, limit=None, order=None, \
                            context=None, count=False, access_rights_uid=None):
        """
        Overwrite of search() method of BaseModel.

        Restricting that only retrieve productcs associated to indicators.

        Please see the description of the :py:meth:`~BaseModel.search`.

        """
        if context is None:
            context = {}
        domain = []
        if not context.get('product_definition', False):
            filters = {'purchase_ok': False, 'sale_ok': False}
            mappers = {'purchase_ok': 'outcome_indicator_id',
                       'sale_ok': 'income_indicator_id'}
            for filter in args:
                if len(filter) == 1:
                    continue
                field, operator, value = filter
                if field in ['purchase_ok', 'sale_ok']:
                    filters[field] = True
            if any(filters.itervalues()):
                domain = [(mappers[field], '!=', False)
                            for field, filter in filters.items() 
                            if filter] or []
#             else:
#                 domain = [(mappers[field], '!=', False)
#                             for field in filters]
#             if args:
#                 domain.append('&')
        return super(product_product, self)._search(cr, user, domain + args, \
                                          offset=offset,
                                          limit=limit,
                                          order=order,
                                          context=context,
                                          count=count,
                                          access_rights_uid=access_rights_uid)

product_product()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
