# -*- coding: utf-8 -*-
'''
Created on Aug 17, 2012

@author: alberto.pacheco
'''
from osv import fields, osv
import StringIO
import base64
import simplejson as json
import netsvc
from tools.translate import _


class df_plan_indicator_entity:

    """
    Python class to store the temporal plan indicator values
    """
    def _load_from_entity(self, entity):

        """
        Loads values from an indicator plan ORM entity.

        :param self: The object pointer.
        :type self: object

        :param entity: Indicator Plan ORM entity.
        :type entity: object

        """

        self.indicator = entity.indicator_id.code
        self.currency = entity.currency_id.name
        self.january = entity.january
        self.february = entity.february
        self.march = entity.march
        self.april = entity.april
        self.may = entity.may
        self.june = entity.june
        self.july = entity.july
        self.august = entity.august
        self.september = entity.september
        self.october = entity.october
        self.november = entity.november
        self.december = entity.december
        self.total_annual = entity.total_annual

    def _load_from_dictionary(self, dictionary):

        """
        Loads values from dictionary values.

        :param self: The object pointer.
        :type self: object

        :param dictionary:  Dictionary values.
        :type dictionary: object

        """

        self.indicator = dictionary['indicator']
        self.currency = dictionary['currency']
        self.january = dictionary['january']
        self.february = dictionary['february']
        self.march = dictionary['march']
        self.april = dictionary['april']
        self.may = dictionary['may']
        self.june = dictionary['june']
        self.july = dictionary['july']
        self.august = dictionary['august']
        self.september = dictionary['september']
        self.october = dictionary['october']
        self.november = dictionary['november']
        self.december = dictionary['december']
        self.total_annual = dictionary['total_annual']

    def __init__(self, data, is_dictionary):

        """
        Creates an instance from data. The data can be a dictionary or a
        plan indicator entity.

        :param self: The object pointer.
        :type self: object

        :param data:  The object data.
        :type data: mixed

        :param is_dictionary: Specifies what kind of data is: True for
                              dictionary data, false for indicator plan entity.
        :type is_dictionary: boolean

        """

        if (is_dictionary):
            self._load_from_dictionary(data)
        else:
            self._load_from_entity(data)

#Python object to store the plan values


class df_plan_entity:

    """
    Python class to store the temporal plan values
    """
    def _load_from_dictionary(self, dictionary):

        """
        Loads values from dictionary values.

        :param self: The object pointer.
        :type self: object

        :param dictionary:  Dictionary values.
        :type dictionary: object

        """

        self.bunched = dictionary['bunched']
        self.childs = [df_plan_entity(item, True) for item in
                       dictionary['childs']]
        self.code = dictionary['code']
        try:
            self.consolidated = dictionary['consolidated']
        except:
            pass
        self.currency = dictionary['currency']
        self.disaggregate = dictionary["disaggregate"]
        self.description = dictionary['description']
        #File version is important to control future changes in
        #Plan serialization
        self.fileVersion = dictionary['fileVersion']
        self.indicatorPlanifications = [df_plan_indicator_entity(item, True)
                                        for item in
                                        dictionary['indicatorPlanifications']]
        self.indicators = [item for item in dictionary['indicators']]
        self.level = dictionary['level']
        self.period = dictionary['period']
        self.state = dictionary['state']
        self.tight = dictionary['tight']
        self.year = dictionary['year']
        self.company = dictionary["company"]
        self.partner = dictionary["partner"]
        self.analytic_account = dictionary["analytic_account"]
        self.measuring_unit = dictionary["measuring_unit"]

    def _load_from_plan(self, plan):
        """
        Loads values from an indicator plan ORM entity.

        :param self: The object pointer.
        :type self: object

        :param plan: Plan entity ORM.
        :type plan: object

        """

        self.disaggregate = plan.disaggregate
        self.tight = plan.tight
        self.period = plan.period
        self.code = plan.code
        try:
            self.consolidated = plan.consolidated
        except:
            pass
        self.year = plan.year
        self.currency = plan.currency.name
        self.state = plan.state
        self.description = plan.description
        self.bunched = False
        self.level = plan.level
        self.childs = [df_plan_entity(item, False) for item in plan.child_ids]
        self.indicatorPlanifications = [df_plan_indicator_entity(item, False)
                                        for item in plan.plan_indicator_ids]
        self.indicators = [item.code for item in plan.indicator_ids]
        self.company = plan.company_id.name
        self.partner = plan.partner_id.name
        self.analytic_account = plan.analytic_account_id.name
        self.measuring_unit = plan.measuring_unit

    def __init__(self, data=None, is_dictionary=False):

        """
        Creates an instance from data. The data can be a dictionary or a
        plan entity.

        :param self: The object pointer.
        :type self: object

        :param data:  The object data.
        :type data: mixed

        :param is_dictionary: Specifies what kind of data is: True for
                              dictionary data, false for indicator plan entity.
        :type is_dictionary: boolean

        """

        currentVersion = 1.00
        # if data is not defined a default serialization version is set.
        self.fileVersion = currentVersion
        if (data == None):
            return
        if (is_dictionary):
            self._load_from_dictionary(data)
        else:
            self._load_from_plan(data)


class df_budget_plan_export(osv.osv_memory):

    """
    Entity to support the export process.

    :param module_file: Data file to export.
    :type module_file: binary

    :param module_filename: The file name.
                            Allowed values: Alphanumeric character string.
    :type module_filename: char

    Related views:
      View:
        Name: df.budget.plan.export.form.view
        Type: form
        Redefines:
        Type redefinition:
    """

    _name = 'df.budget.plan.export'
    _description = "Export planification"

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None,  toolbar=False, submenu=False):

        """
        Changes dynamically the detailed composition of the requested view
        like fields, model, view architecture.

        :param view_id: id of the view or None.
        :type view_id: char

        :param view_type: Type of the view to return if view_id is None ('form',
                     tree', ...)
        :type view_type: char

        :return: Dictionary describing the composition of the requested
                 view (including inherited views and extensions)
        :rtype: dictionary

        """

        if context is None:
            context = {}
        res = super(df_budget_plan_export, self).fields_view_get(cr, uid,
                                                                  view_id,
                                                                  view_type,
                                                                  context,
                                                                  toolbar,
                                                                  False)
        if ((context.get('active_model', '') == 'df.budget.plan') \
                                    and (len(context['active_ids']) > 1)):
            raise osv.except_osv(_('ATTENTION:'),
            _('Please select only one plan to export.'))
        ids = context['active_ids']
        current = self.pool.get('df.budget.plan').browse(cr, uid, ids[0],
                                                         context)
        # if the state is approved or refused...
        if ((current.state != 'model') and (current.state != 'draft') and
            (current.state != 'model') and (current.state != 'displayed')):
            raise osv.except_osv(_('ATTENTION:'),_('Please select only a plan'\
                                       ' in model, draft or displayed state.'))
        return res

    _columns = {
        'module_file': fields.binary('File', filename="module_filename"),
        'module_filename': fields.char('File name', size=64),
    }

    def _get_dictionary_from_instance(self, obj):

        """
        Returns a dictionary given a python type instance with internal.

        :param obj: An object with potencially dependency trees.
                    for calculating.
        :type obj: object

        :return: A graph of objects in dictionary format.
        :rtype: dictionary

        """

        # Gets the dictionary first level of the objects
        dataDict = obj.__dict__

        # for each key
        for k in dataDict.keys():
            current_value = dataDict[k]
            current_value_to_dictionary = self._get_dictionary(current_value)
            dataDict[k] = current_value_to_dictionary
        return dataDict

    def _get_dictionary_from_dictionary(self, dictionary):

        """
        Returns a dictionary given a dictionary wich potencially complex
        objects on it. The dictionary can be partially converted.

        :param dictionary: The dictionary values.
        :type dictionary: dictionary

        :return: A graph of objects in dictionary format.
        :rtype: dictionary

        """
        for k in dict.keys():
            current_value_to_dictionary = self._get_dictionary(dict[k])
            dict[k] = current_value_to_dictionary
        return dict

    def _get_dictionary_from_collection(self, collection):

        """
        Returns a list of a collection but the internal objects are
        converted to dictionaries.

        :param collection: The collection of objects.
        :type collection: dictionary

        :return: A graph of objects in dictionary format.
        :rtype: dictionary

        """
        return [self._get_dictionary(item) for item in collection]

    # Public method to convert any python object to a dictionary.
    # The objects tree are converted to dictionary too.
    # As any tree can't contain cycles.

    def _get_dictionary(self, obj):

        """
        Converts any python object with internal object tree to a
        dictionary. As any tree can't contain cycles.

        :param obj: The object to convert.
        :type obj: object

        :return: A dictionary with object tree.
        :rtype: dictionary

        """
        strT = type(obj).__name__
        if (strT == 'instance'):
            return self._get_dictionary_from_instance(obj)
        else:
            if (strT == 'dict'):
                return self._get_dictionary_from_dictionary(obj)
            else:
                if ((strT == 'list') or (strT == 'tuple')):
                    return self._get_dictionary_from_collection(obj)
        return obj

    def _encode(self, cr, uid, ids, context):

        """
        Encodes the plan selected and creates the download file.

        :param ids: ID of the plan selected.
        :type ids: List

        :return: A base 64 string ready to be writed in the file.
        :rtype: base64.encodestring

        """
        current = self.pool.get('df.budget.plan').browse(cr, uid, ids[0],
                                                         context)
        to_export = df_plan_entity(current, False)
        dictionary = self._get_dictionary(to_export)
        json_str = json.dumps(dictionary)
        string_io = StringIO.StringIO()
        string_io.write(json_str)
        return base64.encodestring(string_io.getvalue())

    def _file_name(self, cr, uid, ids, context):

        """
        Determines the default file name of export process.

        :param ids: ID of the plan selected.
        :type ids: List

        :return: The default name of the file.
        :rtype: char

        """
        current = self.pool.get('df.budget.plan').read(cr, uid, ids[0],
                                                       ['code', 'year'],
                                                       context)
        code = current['code']
        year = current['year']
        file_name = 'budget_plan' + '_' + str(code) + '_' + str(year)
        return file_name

    _defaults = {
        'module_file': lambda s, cr, uid, c: s._encode(cr, uid,
                                                       c['active_ids'],
                                                       c),
        'module_filename': lambda s, cr, uid, c: s._file_name(cr, uid,
                                                              c['active_ids'],
                                                              c),
    }
df_budget_plan_export()


class df_budget_plan_import(osv.osv_memory):

    """
    Entity to support the import process.

    :param module_file: Data file to import.
    :type module_file: binary

    :param state: The state by passing the imported file.
                  Allowed values: [init,plan_exists,plan_error,done]
    :type state: selection

    :param errors: Errors encountered when trying to import the file.
                   Allowed values: Alphanumeric character string.
    :type errors: text

    Related views:
      View:
        Name: df.budget.plan.import.form.view
        Type: form
        Redefines:
        Type redefinition:
    """

    _name = 'df.budget.plan.import'
    _description = "Import planification"

    _columns = {
        'module_file': fields.binary('Planification File',
                                     filename="module_filename"),
        'state': fields.selection([('init', 'init'),
                                  ('plan_exists', 'plan_exists'),
                                  ('plan_error', 'plan_error'),
                                  ('done', 'done')], 'state', readonly=True),
        'errors': fields.text('Errors', readonly=True)
    }

    def _load_dependencies(self, cr, uid, context, plan, result):

        """
        Loads and validates the dependencies of a plan and subplans
        recursively.

        :param plan: The plan entity object.
        :type plan: object

        :param result: A dictionary with validation and dependencies loaded or
                       created.
        :type result: dictionary

        :return: A graph of objects in dictionary format.
        :rtype: dictionary

        """
        company_model = self.pool.get("res.company")
        currency_model = self.pool.get("res.currency")
        indicator_model = self.pool.get("df.indicator")
        partner_model = self.pool.get("res.partner")
        analytic_account_model = self.pool.get("account.analytic.account")

        #Company is an optional value
        if (plan.company != None):
            companies = company_model.search(cr, uid, [('name', '=',
                                                      plan.company)],
                                             context=context)
            if (len(companies) == 0):
                result["errors"].append(_("Company not found: %s")
                                        % plan.company)
            else:
                result["companies"][plan.company] = companies[0]

        currencies = currency_model.search(cr, uid,
                                           [('name', '=', plan.currency)],
                                           context=context)
        if (len(currencies) == 0):
            result["errors"].append(_("Currency not found: %s")
                                    % plan.currency)
        else:
            result["currencies"][plan.currency] = currencies[0]

        has_analytic_accounts = False
        try:
            has_analytic_accounts = plan.analytic_account != None
        except:
            pass
        if (has_analytic_accounts):
            analytic_accounts = analytic_account_model.\
                    search(cr, uid, [('name', '=', plan.analytic_account)],
                           context=context)
            if (len(analytic_accounts) == 0):
                result["errors"].append(_("Analityc account not found: %s")
                               % plan.analytic_account)
            else:
                result["analytic_accounts"][plan.analytic_account] =\
                 analytic_accounts[0]
        #Get the indicators cache
        indicators_cache = result["indicators"]
        # for each plan indicator...
        for ip in plan.indicatorPlanifications:
            # Check if it is not cached previously
            indicator = indicators_cache.get(ip.indicator)
            if (indicator == None):
                # if not... load from db
                indicators = indicator_model.search(cr, uid, [('code', '=',
                                                             ip.indicator)],
                                                    context=context)
                if (len(indicators) == 0):
                    result["errors"].append(_("Indicator not found: %s") %
                                            ip.indicator)
                else:
                    indicator = indicators[0]
            if (indicator != None):
                #if some indicator is found... add to cache
                indicators_cache[ip.indicator] = indicator

        #For each indicator
        for ic in plan.indicators:
            indicator = indicators_cache.get(ic)
            #check if it is in cache...
            if (indicator == None):
                indicators = indicator_model.search(cr, uid,
                                        [('code', '=', ic)], context=context)
                if (len(indicators) == 0):
                    result["errors"].append(_("Indicator not found: %s") % ic)
                else:
                    indicator = indicators[0]
            if (indicator != None):
                #Add to cache
                indicators_cache[ic] = indicator

        #Partner is an optional value
        if (plan.partner != None):
            partners = partner_model.search(cr, uid,
                                [('name', '=', plan.partner)], context=context)
            if (len(partners) == 0):
                result["errors"].append(_("Partner not found: %s")
                                        % plan.partner)
            else:
                result["partners"][plan.partner] = partners[0]

        # get dependencies from all other childs
        for c in plan.childs:
            self._load_dependencies(cr, uid, context, c, result)

    def _validate_dependency(self, cr, uid, context, plan):

        """
        Validate dependencies.

        :param plan: The plan entity object.
        :type plan: object

        :param result: A dictionary with validation and dependencies loaded or
                       created.
        :type result: dictionary

        :return: A dictionary with validation and dependencies loaded
                     or created. Example:
                     {
                      "errors": [],
                      "companies": {},
                      "currencies": {},
                      "groups": {},
                      "indicators": {},
                      "octs": {},
                      "partners": {},
                      "analytic_accounts": {}
                      }
        :rtype: dictionary

        """
        result = {
                  #error list messages
                  "errors": [],
                  "companies": {},
                  "currencies": {},
                  "groups": {},
                  "indicators": {},
                  "octs": {},
                  "partners": {},
                  "analytic_accounts": {}
                  }
        self._load_dependencies(cr, uid, context, plan, result)
        return result

    def back(self, cr, uid, ids, context):

        """
        Back object action. Return to previous workflow state.

        :param ids: ID of the plan selected.
        :type ids: List

        """
        #The back workflow action
        dict_back = {
                        "init": "init",
                        "plan_exists": "init",
                        "plan_error": "init",
                        "done": "done"
                    }
        current = self.browse(cr, uid, ids[0], context=context)
        currentState = current.state
        newState = {"state": dict_back[currentState]}
        self.write(cr, uid, ids[0], newState, context=context)

    def check_import(self, cr, uid, ids, context):

        """
        Check import object action. Validates errors before import file. In
        case of error moves to error workflow state.

        :param ids: ID of the plan selected.
        :type ids: List

        """
        current = self.browse(cr, uid, ids[0], context=context)
        if (current.module_file == False):
            raise osv.except_osv(_('ATTENTION:'), _('Please select a file to '\
                                                 'import.'))
        json_str = base64.decodestring(current.module_file)
        data = None
        try:
            data = json.loads(json_str)
        except:
            raise osv.except_osv(_('ATTENTION:'),
            _('The file is not a plan in valid format.'))
        plan = df_plan_entity(data, True)
        # validate dependencies
        validation = self._validate_dependency(cr, uid, context, plan)
        errors = validation.get("errors")
        # if error ocurred...
        if (len(errors) > 0):
            errors = ""
            for e in validation["errors"]:
                errors = errors + e + "\n"
            # Moves to error workflow state
            # Shows errors.
            values = {'state': 'plan_error', 'errors': errors}
            self.write(cr, uid, ids[0], values, context=context)
        else:
            plan_model = self.pool.get("df.budget.plan")
            other_plans = plan_model.search(cr, uid,
                            [('code', '=', plan.code)], context=context)

            #check another plan exists
            if (len(other_plans) > 0):
                other_plans = plan_model.browse(cr, uid, other_plans,
                                                context=context)
                #Get this one
                other_plan = other_plans[0]
                # if the state is approved or refused...
                if ((other_plan.state != 'model')
                    and (other_plan.state != 'draft')
                    and (other_plan.state != 'displayed')):
                    # it can't be possible
                    errors = _('There is another plan with the same code (%s) '\
                               'and has been approved or refused.'
                               ) % other_plan.code
                    values = {'state': 'plan_error', 'errors': errors}
                    #Move to error state
                    self.write(cr, uid, ids[0], values, context=context)
                    return
                # moves to plan_exists workflow state
                values = {'state': 'plan_exists'}
                self.write(cr, uid, ids[0], values, context=context)
                return
            #Execute merge process
            self._execute_merge(cr, uid, ids, context, plan, validation)

    def _create_plan(self, cr, uid, context, plan_model, current, validation):

        """
        Creates a new plan from scratch.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        :return: A plan
        :rtype: List

        """
        values = {
                  'tight': current.tight,
                  'period': current.period,
                  'code': current.code,
                  'year': current.year,
                  'state': current.state,
                  'description': current.description,
                  'disaggregate': current.disaggregate,
                  'level': current.level,
                  'currency': validation["currencies"][current.currency],
                  'state': current.state,
                  'measuring_unit': current.measuring_unit,
                  'company_id': validation["companies"][current.company] if
                  (current.company != None) else None,
                  'partner_id': validation["partners"][current.partner] if
                  (current.partner != None) else None,
                  'analytic_account_id':
                  validation["analytic_accounts"][current.analytic_account]
                  if (current.analytic_account != None) else None
                  }
        if (current.__dict__.has_key("consolidated")):
            values['consolidated'] = current.consolidated
        return [plan_model.create(cr, uid, values, {"normal_flow":True})]

    def _get_or_create_plan(self, cr, uid, context, plan_model, current,
                            validation):

        """
        Gets or creates a plan.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        :return: A plan
        :rtype: List

        """
        # Gets the DB plan ID
        plan_ids = plan_model.search(cr, uid, [('code', '=', current.code)],
                                     context=context)
        # if no plan loaded...
        if (len(plan_ids) == 0):
            #Creates a plan
            plan_ids = self._create_plan(cr, uid, context, plan_model, current,
                                         validation)
        return plan_ids[0]

    def _update_currency(self, cr, uid, context, plan_model, plan_id, current,
                         validation):

        """
        Updates currency.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        currency_code = current.currency
        currency_id = validation["currencies"][currency_code]
        plan_model.write(cr, uid, [plan_id], {"currency": currency_id},
                         {"normal_flow": True})

    def _update_children(self, cr, uid, context, plan_model, plan_id, current,
                         validation):

        """
        Updates children recursively.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        child_ids = [self._recursive_merge(cr, uid, context, plan_model, c,
                                            validation)
                     for c in current.childs]
        plan_model.write(cr, uid, [plan_id],
                     {"child_ids": [(6, 0, child_ids)]}, {"normal_flow": True})
        pass

    def _update_plan_indicators(self, cr, uid, context, plan_model, plan_id,
                                current, validation):

        """
        Updates plan indicators.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        remove_plan_indicator_ids_action = [(2, pi._id) for pi in
                                            plan_model.browse(cr, uid,
                                                              plan_id,
                                                              context=context).
                                            plan_indicator_ids]
        plan_model.write(cr, uid, [plan_id],
                         {"plan_indicator_ids":
                          remove_plan_indicator_ids_action},
                         {"normal_flow": True})
        plans_indicators = [
                            (0, 0,
                             {
                              "indicator_id":validation["indicators"]
                              [ip.indicator],
                              'currency_id': validation["currencies"]\
                                                                 [ip.currency],
                              "january": ip.january,
                              "february": ip.february,
                              "march": ip.march,
                              "april": ip.april,
                              "may": ip.may,
                              "june": ip.june,
                              "july": ip.july,
                              "august": ip.august,
                              "september": ip.september,
                              "october": ip.october,
                              "november": ip.november,
                              "december": ip.december,
                              "total_annual": ip.total_annual
                             }
                             )
                             for ip in current.indicatorPlanifications
                            ]
        plan_model.write(cr, uid, [plan_id],
                         {"plan_indicator_ids": plans_indicators},
                         {"normal_flow": True})
        pass

    def _update_indicators(self, cr, uid, context, plan_model, plan_id, current,
                           validation):

        """
        Updates indicators.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        update = [(6, 0, [validation["indicators"][c]
                        for c in current.indicators])]
        plan_model.write(cr, uid, [plan_id], {"indicator_ids": update},
                         {"normal_flow": True})

    def _update_company(self, cr, uid, context, plan_model, plan_id, current,
                        validation):

        """
        Updates company.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        company_code = current.company
        if (company_code == None):
            return
        company_id = validation["companies"][current.company]
        plan_model.write(cr, uid, [plan_id], {"company_id": company_id},
                         {"normal_flow": True})

    def _update_partner(self, cr, uid, context, plan_model, plan_id, current,
                        validation):

        """
        Updates partner.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        partner_code = current.partner
        if (partner_code == None):
            return
        partner_id = validation["partners"][current.partner]
        plan_model.write(cr, uid, [plan_id], {"partner_id": partner_id},
                         {"normal_flow": True})

    def _update_analytic_account(self, cr, uid, context, plan_model, plan_id,
                                 current, validation):

        """
        Updates analytic account.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        analytic_account_code = current.analytic_account
        if (analytic_account_code == None):
            return
        analytic_account_id = validation["analytic_accounts"][current.analytic_account]
        plan_model.write(cr, uid, [plan_id], {"analytic_account_id": analytic_account_id},
                         {"normal_flow": True})

    # Updates dependencies.

    def _update_dependencies(self, cr, uid, context, plan_model, plan_id,
                             current, validation):

        """
        Updates dependencies.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        self._update_currency(cr, uid, context, plan_model, plan_id, current,
                              validation)
        self._update_children(cr, uid, context, plan_model, plan_id, current,
                              validation)
        self._update_plan_indicators(cr, uid, context, plan_model, plan_id,
                                     current, validation)
        self._update_indicators(cr, uid, context, plan_model, plan_id, current,
                                 validation)
        self._update_company(cr, uid, context, plan_model, plan_id, current,
                             validation)
        self._update_partner(cr, uid, context, plan_model, plan_id, current,
                             validation)
        self._update_analytic_account(cr, uid, context, plan_model, plan_id,
                                      current, validation)

    def _update_fields(self, cr, uid, context, plan_model, plan_id, current):

        """
        Updates simple fields.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        """
        update = {
                     'tight': current.tight,
                     'period': current.period,
                     'code': current.code,
                     'year': current.year,
                     'state': current.state,
                     'description': current.description,
                     'bunched': current.bunched,
                     'disaggregate': current.disaggregate,
                     'level': current.level,
                     'measuring_unit': current.measuring_unit
                 }
        plan_model.write(cr, uid, plan_id, update, {"normal_flow": True})
        try:
            consolidated = current.consolidated
            plan_model.write(cr, uid, plan_id,
                    {'consolidated': consolidated}, {"normal_flow": True})
        except:
            pass

    def _update_state_workflow(self, cr, uid, context, plan_model, plan_id, 
                               current):

        """
        Updates workflow state.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        """
        wf_service = netsvc.LocalService("workflow")
        wf_service.trg_delete(uid, 'df.budget.plan', plan_id, cr)
        wf_service.trg_create(uid, 'df.budget.plan', plan_id, cr)
        keys = ["budget_plan_draft", "budget_plan_displayed",
                "budget_plan_approved", "budget_plan_rejected"]
        signal = ""
        if (current.state == "draft"):
            signal = "budget_plan_draft"
        elif (current.state == "displayed"):
            signal = "budget_plan_displayed"
        elif (current.state == "approved"):
            signal = "budget_plan_approved"
        elif (current.state == "rejected"):
            signal = "budget_plan_rejected"
        if (signal == ""):
            return
        pos = 0
        while(keys[pos] != signal):
            wf_service.trg_validate(uid, 'df.budget.plan', plan_id, keys[pos],
                                    cr)
            pos = pos + 1
        wf_service.trg_validate(uid, 'df.budget.plan', plan_id, signal,
                                cr)

    def _recursive_merge(self, cr, uid, context, plan_model, current,
                         validation):

        """
        Merges recursively the plan with data loaded from file and
        validation.

        :param plan_model: Plan model ORM object.
        :type plan_model: object

        :param plan_id: Current plan id with target value.
        :type plan_id: integer

        :param current: Current values of plan to be created.
        :type current: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        #Loads or create a plan. Loads if it doesn't exist, else creates it.
        plan_id = self._get_or_create_plan(cr, uid, context, plan_model,
                                           current, validation)
        # Updates dependencies
        self._update_dependencies(cr, uid, context, plan_model, plan_id,
                                  current, validation)
        # Updates simple fields.
        self._update_fields(cr, uid, context, plan_model, plan_id, current)
        # Updates state workflow.
        self._update_state_workflow(cr, uid, context, plan_model, plan_id,
                                    current)
        return plan_id

    # Main merge process.

    def _merge(self, cr, uid, context, plan, validation):

        """
        Merges the plan.

        :param plan: Plan ORM object.
        :type plan: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        plan_model = self.pool.get("df.budget.plan")
        self._recursive_merge(cr, uid, context, plan_model, plan, validation)

    def _execute_merge(self, cr, uid, ids, context, plan, validation):

        """
        Execute the merges process of a plan.

        :param plan: Plan ORM object.
        :type plan: object

        :param validation: Validation object returned by _validate_dependency.
        :type validation: dictionary

        """
        try:
            self._merge(cr, uid, context, plan, validation)
            self.write(cr, uid, ids[0], {'state': 'done'}, context=context)
        except Exception, e:
            errors = _("There were errors importing plan(s)\n%s) ") % e.message
            self.write(cr, uid, ids[0], {'state': 'plan_error', 'errors':
                                      errors}, context=context)

    def load(self, cr, uid, ids, context):

        """
        Load a file plan, validates and execute the merge process.

        :param ids: ID of the plan to be merged.
        :type ids: List

        """
        current = self.browse(cr, uid, ids[0], context=context)
        json_str = base64.decodestring(current.module_file)
        data = json.loads(json_str)
        plan = df_plan_entity(data, True)
        validation = self._validate_dependency(cr, uid, context, plan)
        errors = validation.get("errors")
        if (len(errors) > 0):
            errors = ""
            for e in validation["errors"]:
                errors = errors + e + "\n"
            values = {'state': 'plan_error', 'errors': errors}
            self.write(cr, uid, ids[0], values, context=context)
        else:
            self._execute_merge(cr, uid, ids, context, plan, validation)

    def refresh(self, cr, uid, ids, context):

        """
        Refresh the plan list after the merge process finish.

        :param ids: ID of the plan to be merged.
        :type ids: List

        :return: Return openerp action, in this case refresh plan view.
        :rtype: dictionary

        """
        mod_obj = self.pool.get('ir.model.data')
        act_obj = self.pool.get('ir.actions.act_window')
        action_id = mod_obj.get_object_reference(cr, uid, 'df_budget_planning',
                                                 'df_action_budget_plan_form'
                                                 )[1]
        result = act_obj.read(cr, uid, [action_id], context=context)[0]
        return result

    _defaults = {
        'state': 'init',
    }

df_budget_plan_import()
