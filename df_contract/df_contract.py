from datetime import date, time, datetime, timedelta
from tools.translate import _
from addons.crm.crm import crm_case
from addons.crm.crm_lead import crm_lead 
from addons.mail.mail_message import to_email
from osv import fields, osv
from string import count
from openerp import SUPERUSER_ID
from lxml import etree



AVAILABLE_TYPES = [('fcontract', 'Frame Contract'), ('contract', 'Contract'), ('supplement', 'Supplement')] 

AVAILABLE_STATES = [
    ('draft', 'Draft'),
    ('proform', 'Proform'),
    ('pending', 'Pending'),
    ('approval', 'Approved'),
    ('active', 'Active'),
    ('cancel', 'Cancelled'),
    ('done', 'Closed')
]
class df_contract_proform_detail_line(osv.osv):
    '''Detail lines of the proform and contract - Customer Relationship Manager '''
    
    _name = 'df.contract.detail_line'
    #    _inherits = {'vindsor_ctto_tran.oportunity':'line_oportunity'}
    _description = 'Detail lines of the proform and contract'
    
    
    def _amount_line(self,cr, uid, ids, field_name, args, context=None):
        
        res = {}
        
        if context is None:
            context = {}
#        
        amount = 0.0
        for line in self.browse(cr, uid, ids, context=context):
            amount = line.price * line.quantity
            res[line.id] = amount
            
        
        return res
    
#    def _check_description(self, cr, uid, ids):
#        
#        if len(ids) > 0:
#            
#            line = self.browse(cr, uid, ids[0])
#            if line.line_id and line.line_id.type == 'fcontract':
#                sql = "SELECT count(*) FROM df_contract_detail_line as dl join df_contract as c on c.id = dl.line_id where c.id= %d and dl.description = '%s' and dl.company_id = %r and dl.account_analytic_id = %x" % (line.line_id.id,line.description,line.company_id.id, line.account_analytic_id.id)
#                cr.execute(sql);
#                count = cr.fetchone()[0]
#                if count > 1:
#                    return False
#            else:
#                return True
#        return True
#    def _supplement_amount_product(self, cr, uid, ids, context=None):
#
#        contract = self.pool.get("df.contract").browse(cr, uid, ids, context)
#        parent_contract = contract.parent_id
#        parent_ctto = [l for l in parent_contract.lines_ids]
#        supplement = self.browse(cr, uid, ids[0], context)
#        
#        if supplement.supplement_amount == 'reduction' or supplement.supplement_amount == 'execution':
#            for s in parent_contract.supplement_ids:
#                for s_line in s.lines_ids:
#                    if s_line.line_product.id not in [line.line_product.id for line in parent_ctto]:
#                        return False
#                    else:
#                            return True
#        return True
#                         raise osv.except_osv(_("Error"), _("It is necessary to eliminate the product '%s' of the line of detail of the supplement '%s' because father does not belong to the line of details of the contract '%s'.") % (s_line.line_product.name,s.name,parent_contract.number))
    
    def _check_quantity(self, cr, uid, ids, context=None):

        line_obj = self.browse(cr, uid, ids[0], context)

        if line_obj.quantity >= 999999999999.99 or line_obj.price == 0:
            return False
        else:
            return True   
        
    def _check_price(self, cr, uid, ids, context=None):

        line_obj = self.browse(cr, uid, ids[0], context)

        if line_obj.price >= 999999999999.99 or line_obj.price == 0:
            return False
        else:
            return True
        
    def _check_start_date(self, cr, uid, ids, context=None):
        for line in self.browse(cr, uid, ids,context):
            if(line.start_date):
                current_date=line.line_id.current_date
                emission_date=line.line_id.emission_date
                start_date=line.line_id.filing_date
                validity_date=line.line_id.validity_date
                if line.start_date >=emission_date and line.start_date <=validity_date and line.start_date <=current_date and line.start_date >= start_date:
                    return True
                else:
                    return False
                if emission_date <= line.start_date and validity_date >= line.start_date and start_date <= line.start_date:
                    return True
                else:
                    return False
        return True
    
       
    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        res = super(df_contract_proform_detail_line,self).fields_view_get(cr, uid, view_id=view_id, view_type=view_type, context=context, toolbar=toolbar, submenu=submenu)
        if 'purchases' in context:
            doc = etree.XML(res['arch'])
            for node in doc.xpath("//field[@name='line_product']"):
                if context['purchases'] == True:
                    node.set('domain', "[('purchase_ok', '=', True)]")
                else:
                    node.set('domain', "[('sale_ok', '=', True)]")

            res['arch'] = etree.tostring(doc)
        return res

    _columns = {
        'name': fields.char('Name', size=64),
        'quantity': fields.float('Quantity'),
        'description':fields.char('Description', size=64),
        'price': fields.float('Price'),
#        'amount': fields.float('Amount',required=True),
        'amount': fields.function(_amount_line,string='Amount', type='float'),
        #    Muchos a Uno
        'line_id': fields.many2one('df.contract', 'proform', required=True),
        'currency_id': fields.many2one('res.currency', 'Currency'), # Moneda
#        'currency_id':fields.char('Currency', size=64),    
        #'line_oct': fields.many2one('vindsor_cat.oct', 'O C T'),                # O C T
        #'line_grupo': fields.many2one('vindsor_ctto_cat_gap.grupo', 'Group'),                # Grupos
        #'line_actividad': fields.many2one('vindsor_ctto_cat_gap.actividad', 'Activity'),    # Actividades
#        'line_project': fields.many2one('project.project', 'Project'), # Proyectos
        'line_employee': fields.many2one('hr.employee', 'Employee'),
        'line_product': fields.many2one('product.product', 'Product'),
        #'line_op_doc_financ': fields.many2one('vindsor.documentofinanciero', 'Financial document'),
        #'line_indicador': fields.many2one('vindsor_cat.indfin', 'Indicators')
        'account_analytic_id':fields.many2one('account.analytic.account', 'Analytic Account'),
        'start_date': fields.date('Projection Date'),
        'note': fields.text('Note'),
        'type_contract':fields.char('Type Contract', size=64, store=False),
        'company_id': fields.many2one('res.company', 'Company', required=True),
        
    }
   
     
    _constraints = [#(_check_description,'The description of detail lines in Frame Contracts must be unique!',['description']),
                    (_check_quantity, _("Error! The quantity in the line can not be a big number or 0."), ['quantity']),
                    (_check_price, _("Error! The price in the line can not be a big number or 0."), ['price']),
                    (_check_start_date, _("Error! The projection date in the line can not be greater than signature date or less than due date of the contract."), ['start_date','validity_date']),
#                    (_supplement_amount_product, _("Error! It is necessary to eliminate the product '%s' of the line of detail of the supplement '%s' because father does not belong to the line of details of the contract '%s'."), ['supplement_amount'])
                   
                    ]
    
#    def _currency_default(self,cr, uid,context=None):
#        if 'company_id' in context:
#            company_object = self.pool.get("res.company")
#            company = company_object.browse(cr, uid, context['company_id'])
#            if company:
#                return company.currency_id.id
#            else:
#                return False
#        else:
#            return False
    
    def _currency_default_parther(self,cr, uid,context=None):
        if 'pricelist_id' in context:
            pricelist_object = self.pool.get("product.pricelist")
            pricelist = pricelist_object.browse(cr, uid, context['pricelist_id'])
            if pricelist:
                return pricelist.currency_id.id
            else:
                return False
        else:
            return False
      
    _defaults = {
        'quantity': 1,
        'currency_id':_currency_default_parther,
        'start_date': lambda self, cr, uid, context : context['start_date'] if context and 'start_date' in context else datetime.now(),
        'type_contract':lambda self, cr, uid, context : context['type'] if context and 'type' in context else "",
        'company_id':lambda self, cr, uid, context : context['company_id'] if context and 'company_id' in context else self.pool.get('res.users').browse(cr, uid, uid, context).company_id.id,
     }
    
    def onchange_product_units(self, cr, uid, ids, pricelist_id, product_id, price_unit, quantity, partner_id, current_date, description, currency_id, context=None):
        """
        onchange handler of product_id.
        """
        if context is None:
            context = {}
        
        res = {'value': {'price_unit': price_unit or 0.0, 'description': description or ''}}
        
        if not product_id:
            return res

        product_product = self.pool.get('product.product')
        res_partner = self.pool.get('res.partner')
        product_pricelist = self.pool.get('product.pricelist')
        
        # - check for the presence of partner_id and pricelist_id
        if not pricelist_id:
            raise osv.except_osv(_('No Pricelist !'), _('You have to select a pricelist.'))
        if not partner_id:
            raise osv.except_osv(_('No Partner!'), _('You have to select a partner.'))
        
                # - determine name and notes based on product in partner lang.
        lang = res_partner.browse(cr, uid, partner_id).lang
        context_partner = {'lang': lang, 'partner_id': partner_id}
        product = product_product.browse(cr, uid, product_id, context=context_partner)
        res['value'].update({'name': product.name, 'description': product.name})
        
        if (product.standard_price) and (product.list_price < product.standard_price):
            warning = {
                   'title': _('Alert'),
                   'message': _("The selling price %s for product %s must be greater than the cost price %s.") % (product.list_price,product.name,product.standard_price)
                }
            res['warning'] = warning
          
        # - check that uom and product uom belong to the same category
        product_uom_po_id = product.uom_po_id.id
        uom_id = product_uom_po_id
        
        # - determine product_qty and date_planned based on seller info
        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)

        # - determine price_unit and taxes_id
        price = product_pricelist.price_get(cr, uid, [pricelist_id],
                    product_id, quantity or 1.0, partner_id, {'uom': uom_id, 'date': current_date})[pricelist_id]
        
        temp = self.onchange_rate(cr, uid, ids, currency_id, quantity, pricelist_id, price, product_id, partner_id, current_date, context)['value']
#        temp = self.onchange_rate(cr, uid, ids, currency_id, quantity, pricelist_id, price, product_id, partner_id, current_date, context)
        res['value'].update(temp)
        
             
        return res
    
    def onchange_rate(self, cr, uid, ids, currency_id, quantity, pricelist_id, price, product_id, partner_id, current_date, context=None):
        
        res = {}
        value = {}
        if not product_id:
            return res
        
        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)
        
        currency = None
        product_pricelist = self.pool.get('product.pricelist')
        
        product_product = self.pool.get('product.product')
        product = product_product.browse(cr, uid, product_id, context)
        product_uom_po_id = product.uom_po_id.id
        uom_id = product_uom_po_id
        partner = self.pool.get('res.partner').browse(cr, uid, partner_id, context)
        
        price_list_obj = product_pricelist.browse(cr, uid, [pricelist_id], context)[0]
        
        if currency_id:
            currency = self.pool.get('res.currency').browse(cr, uid, currency_id, context=context)
        else:
            
            currency = self.pool.get('res.company').browse(cr, uid, partner.company_id.id, context=context).currency_id
        
        if price_list_obj.currency_id.id != currency.id:
            value['price'] = price * currency.rate
#            res['price'] = price * currency.rate
        else:
            value['price'] = price
#            value['price'] = product_pricelist.price_get(cr, uid, [pricelist_id],
#                    product_id, quantity or 1.0, partner_id, {'uom': uom_id, 'date': current_date})[pricelist_id]
#            res['price'] = product_pricelist.price_get(cr, uid, [pricelist_id],
#                    product_id, quantity or 1.0, partner_id, {'uom': uom_id, 'date': current_date})[pricelist_id]
        value['amount'] = value.get('price')
#        res['amount'] = res['price'] * quantity
        res['value'] = value
        
        return res
    
    def onchange_quantity(self, cr, uid, ids, quantity, price, product_id, context=None):
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
         
        if not context:
            context = {}
            context.update({'lang': user.context_lang})
       
        quantity = quantity if quantity else 1
        if quantity > 9999999999999:
            raise osv.except_osv(_('Error!'), _('The quantity in the line can not be a big number.'))
        price = price if price else 1.00
        if price > 999999999999.99:
            raise osv.except_osv(_('Error!'), _('The price in the line can not be a big number.'))
        
        res = {}
        
        if not product_id:
            return res
        
        product_product = self.pool.get('product.product')
        product = product_product.browse(cr, uid, product_id, context)
        if (product.standard_price) and (price < product.standard_price):
           warning = {
                'title': _('Alert'),
                'message': _("The selling price %s for product %s must be greater than the cost price %s.") % (price,product.name,product.standard_price)
                    }
           res['warning'] = warning
        res['price'] = price
        res['quantity'] = quantity
        res['amount'] = res['price'] * res['quantity']
        
        return res
    
    def onchange_start_date(self, cr, uid, ids, current_date, start_date, validity_date, emission_date, filing_date, context=None):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        if start_date > current_date:
            raise osv.except_osv(_('Error!'), _('The projection date in the line can not be greater than current date of the contract.'))
        if start_date > validity_date:
            raise osv.except_osv(_('Error!'), _('The projection date in the line cannot be major than the due date of the contract.'))
        if start_date < emission_date:
            raise osv.except_osv(_('Error!'), _('The projection date in the line can not be greater than emission date of the contract.'))
        if start_date < filing_date:
            raise osv.except_osv(_('Error!'), _('The projection date in the line can not be greater than filing date of the contract.'))
    
       
    def write(self, cr, uid, ids, vals, context=None):

        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context=context)
            context.update({'lang':user.context_lang})
        
        line = self.browse(cr, uid, ids[0], context)
        
        if line.line_product and 'price' in vals and 'quantity' in vals:
            vals.update({'amount': float(vals.get('price', False)) * int(vals.get('quantity'))})
        elif line.line_product and 'price' in vals and not 'quantity' in vals and line:    
            vals.update({'amount': float(vals.get('price', False)) * line.quantity})
        elif line.line_product and 'quantity' in vals and not 'price' in vals and line:
            vals.update({'amount': int(vals.get('quantity', False)) * line.price})
        
        return super(df_contract_proform_detail_line, self).write(cr, uid, ids, vals, context)
    
    def create(self, cr, uid, vals, context=None):
        currency_id = vals.get("currency_id", False)
        price = vals.get("price", False)
        line_product = vals.get("line_product", False)
        currencies = self.pool.get('df.contract')._contract_currencies(cr)
        
        if not currency_id in currencies:
           for currency in self.pool.get('res.currency').browse(cr, uid, [currency_id], context=context):
                self.pool.get('df.contract')._create_currency_field(currency)
        vals.update({'amount': float(vals.get('price', False)) * float(vals.get('quantity', False))})
        
        return super(df_contract_proform_detail_line, self).create(cr, uid, vals, context);
    
    def unlink(self, cr, uid, ids, context=None):
        
        currencies = self.pool.get('df.contract')._contract_currencies(cr, ids)
        
        for line in self.browse(cr, uid, ids, context):
            if not line.currency_id.id in currencies:
                 self.pool.get('df.contract')._delete_currency_field(line.currency_id.name)
            
        return super(df_contract_proform_detail_line, self).unlink(cr, uid, ids, context)

df_contract_proform_detail_line()


def _initial_currency_amount(self, cr, uid, ids, field_name, arg, context=None):
    result = {}
    for record in self.browse(cr, uid, ids, context=context):
        result[record.id] = reduce(lambda r, l: r + l.amount, filter(lambda l: l.currency_id.id == arg.get('currency_id', 0), record.lines_ids), 0)
    return result

def _current_currency_amount(self, cr, uid, ids, field_name, arg, context=None, Real=True):
    result = _initial_currency_amount(self, cr, uid, ids, field_name, arg, context)
    for record in self.browse(cr, uid, ids, context=context):
        if record.type in ['fcontract', 'contract'] and record.supplement_ids:
            for splto in record.supplement_ids:
                if splto.supplement_amount and splto.supplement_amount in ['extension', 'reduction']:
                    if splto.supplement_amount == 'extension' and (Real == False or (Real == True and splto.state == "active")):
                        result[record.id] = reduce(lambda r, l: r + l.amount, filter(lambda l: l.currency_id.id == arg.get('currency_id', 0), splto.lines_ids), result[record.id])
                    elif splto.supplement_amount == 'reduction' and (Real == False or (Real == True and splto.state == "active")):
                        result[record.id] = reduce(lambda r, l: r - l.amount, filter(lambda l: l.currency_id.id == arg.get('currency_id', 0), splto.lines_ids), result[record.id])
        
    return result

def _pending_currency_amount(self, cr, uid, ids, field_name, arg, context=None, Real=True):
    result = _current_currency_amount(self, cr, uid, ids, field_name, arg, context, Real)
    for record in self.browse(cr, uid, ids, context=context):
        if record.type == 'fcontract' and record.contract_ids:
            
            contract_ids = map(lambda contract: contract.id, filter(lambda contractx: Real == False or (Real == True and contractx.state == 'active'), record.contract_ids))
            contracts_amounts = _current_currency_amount(self, cr, uid, contract_ids, field_name, arg, context, Real)
            for contract_id in contracts_amounts.keys():
                result[record.id] -= contracts_amounts.get(contract_id) 
                if result[record.id] < 0.0 and record.import_amount == 0.0:
#                if result[record.id] < 0 and float(record.import_amount.split(' ')[0]) == 0:
                    result[record.id] = 0.0
            
        if record.type in ['fcontract', 'contract'] and record.supplement_ids:
            for splto in record.supplement_ids:
                if splto.supplement_amount and splto.supplement_amount == 'execution' and (Real == False or (Real == True and splto.state == "active")):
                    for line in splto.lines_ids:
                        if line.currency_id.id == arg.get('currency_id', 0):
                            result[record.id] -= line.amount
                            if result[record.id] < 0.0 and record.import_amount == 0.0:
                                result[record.id] = 0.0
    return result

class df_contract(osv.osv):
    """ Contract Case """
    _name = "df.contract"
    _description = "Contract"   
    _inherit = "crm.lead"
    
#    def view_header_get(self, cr, uid, view_id, view_type, context=None):
#        def _get_header_from_type(type, plural):
#            if type == 'contract':
#                return _('Contracts') if plural == True else _('Contract')
#            elif type == 'fcontract':
#                return _('Frame Contracts') if plural == True else _('Frame Contract')
#            elif type == 'supplement':
#                return _('Supplements') if plural == True else _('Supplement')
#        
#        if context == None:
#            context = {}
#        type = context.get('type')
#        header = False
#        if view_type == 'form':
#            header = _get_header_from_type(type, False)
#            header = _(header)
#        elif view_type in ['tree', 'search']:
#            header = _get_header_from_type(type, True)
#            header = _(header)
#        return header
    
    def button_dummy(self, cr, uid, ids, context=None):
        return True

    
    def _validity_date_progress(self, cursor, user, ids, name, arg, context=None):
    
        res = {}
        for contract in self.browse(cursor, user, ids, context=context):
            filing_date = datetime.strptime(contract.filing_date, '%Y-%m-%d')
            validity_date = datetime.strptime(contract.current_date, '%Y-%m-%d')
            today = datetime.today()
            total_days = validity_date - filing_date
            init_date = today
            if today < filing_date:
                init_date = filing_date
            current_days = validity_date - init_date
            current_days_number = current_days.days
            
            if current_days_number < 0:
                current_days_number = 0
            if total_days.days == 0:
                res[contract.id] = 0;
            else:
                res[contract.id] = current_days_number * 100 / total_days.days
            
        return res
    
    def _one_month_after_date(self, cr, uid, ids, field_name, args, context=None):
        """
        return one month after date
        """
        result = {}
        for contract in self.browse(cr, uid, ids, context=context):
            validity_date = datetime.strptime(contract.validity_date, '%Y-%m-%d')
            today = datetime.today()
            current_months = abs(today.year - validity_date.year) * 12 + today.month - validity_date.month
             
            if current_months < 0:
                result[contract.id] = 1
            else:
                result[contract.id] = 0
        return result
    
    def _import_amount(self,cr, uid, ids, field_name, args, context=None):
        res = {}
        for contract in self.browse(cr, uid, ids, context=context):
            res[contract.id] = 0.0
            base_currency_id = contract.company_id.currency_id.id
            
            amount = 0.0
            for line in contract.lines_ids:
                if line.currency_id.id == base_currency_id:
                    amount = amount + line.amount
                else:
                    plus_amount = self.pool.get('res.currency').compute(cr, uid, line.currency_id.id, base_currency_id, line.amount, context=context)
                    amount = amount + plus_amount
            
#            result[contract.id] = str(amount) + ' ' + contract.company_id.currency_id.name
            res[contract.id] = amount
        
        return res
    

    
    def name_get(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if not ids:
            return []
        res = []
        data = self.read(cr, uid, ids, ['state', 'number', 'name', 'serie'], context=context)
        for record in data:
            if record['state'] in ['active', 'done']:
                if record['serie']:
                    number = record['number'] + '-' + str(record['serie'])
                    rep = "/".join([number, record['name']])
                    res.append((record['id'], rep))
                else:
                    rep = "/".join([record['number'], record['name']])
                    res.append((record['id'], rep))
            else:
                res.append((record['id'], record['name']))
        return res
    
    _columns = {
        # inherited from crm.lead
        'categ_id': fields.many2one('crm.case.categ', 'Category', domain="[('object_id.model', '=', 'df.contract')]"),
        'user_id': fields.many2one('res.users', 'User', select=1),
        'message_ids': fields.one2many('mail.message', 'res_id', 'Messages', domain=[('model', '=', _name)]),
        'type': fields.selection(AVAILABLE_TYPES, 'Contract Type', help="Type is used to separate diferent types of contract"),
#        'number': fields.char('Number', size=64),
        'number': fields.char('Number', size=64, select=True, help="Unique number of the document contract, computed automatically when the contract is created."),
        'origin': fields.char('Document Origin', size=64),
        'payment_instrument': fields.char('Payment instrument', size=64, help="Financial Document through which payments will be made in the bills associated with the contract."),
#        'collection_instrument': fields.char('Collection instrument', size=64),
        'serie': fields.integer("Serie"),
        'company_id': fields.many2one('res.company', 'Company', required=True),
        
        'department_id': fields.many2one('hr.department', 'Department', \
                        select=True, help='When sending mails, the default email address is taken from the department.', readonly=True),
        'sales': fields.boolean('Sales'),
        'current_date': fields.date('Current Date' , help="Constantly updated date from the end date, depending on the type of supplement." ),
        'filing_date': fields.date('Filing Date', help="Validity date of the contract." ),
        'validity_date': fields.date('Validity Date' , help="Contract expiration date. This was from the date of issue plus the number of days the type of contract."),
        'send_date': fields.date('Send Date', help="Date the document procurement firm sends another Company."),
        'emission_date': fields.date('Emission Date', help="Emission date of the contract."),
        'purchases': fields.boolean('Purchases'),
        
        'state': fields.selection(AVAILABLE_STATES, 'State', size=16, readonly=True,
                                  help='The state is set to \'Draft\', when a contract is created.\
                                  \nIf the contract proform is open the state is set to \'Proform\'.\
                                  \nWhen the contract is done, the state is set to \'Closed\'.\
                                  \nIf the contract proform needs to be reviewed then the state is set to \'Pending\'.'),
        # Proform relations - many2one
        'contract_type_id': fields.many2one('df.contract_config.contract_type', 'Type of contract'),
        'state_type_id': fields.many2one('df.contract_config.state_types', 'Type of state'),
        'partner_id': fields.many2one('res.partner', 'Customer/Supplier', ondelete='restrict'),
        'partner_address_id': fields.many2one('res.partner.address', 'Partner Contact', domain="[('partner_id','=',partner_id),('name','!=',' ')]",required=True),
        'employee_id': fields.many2one('hr.employee', 'Employee', help="Responsible worker to proceed with the contract may or may not match the user who creates and updates the procurement document."),
        'employee_job_id': fields.related('employee_id', 'job_id', type='many2one', relation='hr.job', string='Job',readonly=True),
        'import_amount': fields.function(_import_amount,string='Import Amount', type='float'),
        
        'lines_ids': fields.one2many('df.contract.detail_line', 'line_id', 'Detail lines'),
#        'bank_ids': fields.many2one('res.partner.bank', 'Company Account',
#                                      help="Bank account to which you"),
        'pricelist_id':fields.many2one('product.pricelist', 'Pricelist',  help="Pricelist for current contract."),
        'currency_related': fields.related('pricelist_id', 'currency_id', type='many2one', relation='res.currency', string='Currency',readonly=True),
        'bank_ids': fields.many2many('res.partner.bank', 'bank_contract_rel', 'contract_id', 'partner_bank_id', 'Bank', domain="[('partner_id','=',partner_id)]"),
       # contract fields.....        
        'commercial_ref': fields.char('Commercial Reference', size=40, help="Commercial Reference."),
        'client_ref':fields.char('C/S Reference', size=256, help="Customer/Supplier Reference."),        
        'validity_date_progress': fields.function(_validity_date_progress, string='Progress', type='float'),
        'one_month_after_date': fields.function(_one_month_after_date, type='boolean', string='One mounth after date'),
        #'actual_validity_date': fields.date('Actual Date of validity'),
        #hierarchical fields        
        'parent_id': fields.many2one('df.contract', 'Parent Contract'),
        'contract_ids': fields.one2many('df.contract', 'parent_id', 'Contracts', domain=[('type', 'in', ['contract'])]),
        'supplement_ids': fields.one2many('df.contract', 'parent_id', 'Supplements', domain=[('type', 'in', ['supplement'])]),
        #analytic account
        'account_analytic_id': fields.many2one('account.analytic.account', 'Analytic Account'),
        
        
        
        }
    
    def __init__(self, pool, cr):
        cols = ['name', 'partner_id', 'categ_id', 'user_id', 'message_ids', 'number','origin', 'section_id', 'filing_date', 'contract_type_id', 'state_type_id',
                'employee_id', 'lines_ids', 'commercial_ref', 'client_ref', 'validity_date', 'parent_id',
                'description', 'contract_ids', 'supplement_ids', 'priority', 'current_date','company_id','supplement_amount','partner_address_id',
                'supplement_validity','serie','pricelist_id']
        
        for column in cols:
#            if column in self._columns and column == "number":
#                self._columns[column].states.update({'proform':[('readonly', True)], 'active':[('readonly', True)], 'done':[('readonly', True)], 'cancel':[('readonly', True)]})
            if column in self._columns and column == 'filing_date':
                self._columns[column].states.update({'active':[('readonly', True)], 'proform':[('readonly', True)], 'done':[('readonly', True)], 'cancel':[('readonly', True)]})
            elif column in self._columns and column != 'number' and column != 'filing_date':    
                self._columns[column].states.update({'approval':[('readonly', True)], 'active':[('readonly', True)], 'proform':[('readonly', True)], 'done':[('readonly', True)], 'cancel':[('readonly', True)]})
            
        super(df_contract, self).__init__(pool, cr);
        
        
        if self._exists_detail_lines_table(cr) == True:
            
            currencies = self._contract_currencies(cr)
            
            if currencies:
                for currency in pool.get('res.currency').browse(cr, None, currencies, None):
                    self._create_currency_field(currency)
        
    def onchange_price_list(self, cr, uid, ids, pricelist_id, lines_ids, partner_id, current_date, context=None):
        """
        onchange handler of product_id.
        """
        if context is None:
            context = {}
       
        res = {}
        temp_exists = {}        
        lines_contract = []
        
        # - determine product_qty and date_planned based on seller info
        if not current_date:
            current_date = fields.date.context_today(self, cr, uid, context)
            
        product_pricelist = self.pool.get('product.pricelist')
        line_model = self.pool.get('df.contract.detail_line')
        product_product = self.pool.get('product.product')
        
        for line in lines_ids:
            if line[0] == 2:
                line_model.unlink(cr, uid, [line[1]])
            if line[0] == 4:
                temp_exists = {}
                id = line[1]                
                line_obj = line_model.browse(cr, uid, id, context)
                quantity = line_obj.quantity
                product = line_obj.line_product
                currency_id = line_obj.currency_id.id
                description = line_obj.description
                price = line_obj.price
                amount = line_obj.amount
                account_analytic_id = line_obj.account_analytic_id.id
                
                temp_exists.update({ 'account_analytic_id': account_analytic_id, 'amount': amount, 'quantity': quantity, 'description': description,'line_product': product.id, 'currency_id': currency_id,})
                
            elif line[0] == 0:
                temp = line[2]
                quantity = temp['quantity']
                product = product_product.browse(cr, uid, temp['line_product'], context)
                currency_id = temp['currency_id']
                price = temp['price'] if 'price' in temp else 0.0
                
            elif line[0] == 1:
                temp_exists = {}
                id = line[1]                
                line_obj = line_model.browse(cr, uid, id, context)
                temp = line[2]
                product_id = temp['line_product'] if 'line_product' in temp else line_obj.line_product.id
                product = product_product.browse(cr, uid, product_id, context)
                currency_id = temp['currency_id'] if 'currency_id' in temp else  line_obj.currency_id.id
                quantity = temp['quantity'] if 'quantity' in temp else  line_obj.quantity
                price = temp['price'] if 'price' in temp else  line_obj.price
                
                description = temp['description'] if 'description' in temp else line_obj.description
                amount = temp['amount'] if 'amount' in temp else line_obj.amount
                account_analytic_id = temp['account_analytic_id'] if 'account_analytic_id' in temp else line_obj.account_analytic_id.id
            
                temp_exists.update({ 'account_analytic_id': account_analytic_id, 'amount': amount, 'quantity': quantity, 'description': description,'line_product': product.id, 'currency_id': currency_id,})
            
                uom_id = product.uom_po_id.id
            
            temp_rate = line_model.onchange_rate(cr, uid, ids, currency_id, quantity, pricelist_id, price, product.id, partner_id, current_date, context)['value']
            
            if line[0] == 4 or line[0] == 1:
                temp_exists.update(temp_rate)
                line[2] = temp_exists
                lines_contract.append((1, line[1], line[2]))
            elif line[0] == 0:
                line[2].update(temp_rate)
                lines_contract.append((0, 0, line[2]))
        
        if lines_contract:
            res.update({ 'lines_ids': lines_contract })
        
        return { 'value': res }
    
    def _delete_currency_field(self, currency_name):
        if 'initial_currency_amount_' + currency_name in self._columns.keys():
            del self._columns['initial_currency_amount_' + currency_name]
            del self._all_columns['initial_currency_amount_' + currency_name]
        if 'current_currency_amount_' + currency_name in self._columns.keys():
            del self._columns['current_currency_amount_' + currency_name]
            del self._all_columns['current_currency_amount_' + currency_name]
        if 'pending_currency_amount_' + currency_name in self._columns.keys():
            del self._columns['pending_currency_amount_' + currency_name]
            del self._all_columns['pending_currency_amount_' + currency_name]
    
    def _create_currency_field(self, currency):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(self, None, None, context=None)
        context = {}
        context.update({'lang':user.context_lang})
        field_name = 'initial_currency_amount_' + currency.name
        field_help = _("The Initial Quantity is the studied value of the lines of detail.")
        field = fields.function(_initial_currency_amount, string=currency.name,
                    arg={
                        'currency_id':currency.id,
                    }, type='float', help=field_help)
        self._columns[field_name] = field;
        self._all_columns[field_name] = fields.column_info(field_name, self._columns[field_name]);
        
        field_name = 'current_currency_amount_' + currency.name
        field_help = _("The Current Quantity is the initial quantity updated with the quantities of the Supplements that father modifies the amount of the Contract, be already of extension or reduction.")
        field = fields.function(_current_currency_amount, string=currency.name,
                     arg={
                         'currency_id':currency.id,
                     }, type='float', help=field_help)
        self._columns[field_name] = field;
        self._all_columns[field_name] = fields.column_info(field_name, self._columns[field_name]);
        
        field_name = 'pending_currency_amount_' + currency.name
        field_help = _("The Hanging Quantity is what stays for hiring of the current quantity.")
        field = fields.function(_pending_currency_amount, string=currency.name,
                    arg={
                        'currency_id':currency.id,
                    }, type='float', help=field_help)
        self._columns[field_name] = field;
        self._all_columns[field_name] = fields.column_info(field_name, self._columns[field_name]);
    
#    def _create_currency_field(self, currency):
#        field_name = 'initial_currency_amount_' + currency.name
#        field = fields.function(_initial_currency_amount, string=currency.name, method=True,
#                    arg={
#                        'currency_id':currency.id,
#                    }, type='float',readonly=True)
#        self._columns[field_name] = field;
#        
#        field_name = 'current_currency_amount_' + currency.name
#        field = fields.function(_current_currency_amount, string=currency.name, method=True,
#                     arg={
#                         'currency_id':currency.id,
#                     }, type='float',readonly=True)
#        self._columns[field_name] = field;
#        
#        field_name = 'pending_currency_amount_' + currency.name
#        field = fields.function(_pending_currency_amount, string=currency.name, method=True,
#                    arg={
#                        'currency_id':currency.id,
#                    }, type='float',readonly=True)
#        self._columns[field_name] = field;

    #to get current used currencies by contracts
#    def _contract_currencies(self, cr, miss_line_ids=None):
#                
#        ctto = self.pool.get('df.contract')
#        
##       company = self.pool.get('res.company')
#        cmp_ids = []
#        cmp_ids = ctto.distinct_field_get(cr, SUPERUSER_ID, 'company_id', '', limit=1)
#        data = company.read(cr, SUPERUSER_ID, cmp_ids, ['currency_id'])
#        return [data[0]['currency_id'][0]]
    
    def _contract_currencies(self, cr, miss_line_ids=None):
                
        ctto = self.pool.get('df.contract')
        pricelist = self.pool.get('product.pricelist')

        cmp_ids = []
        cmp_ids = ctto.distinct_field_get(cr, SUPERUSER_ID, 'pricelist_id', '', limit=1)
        data = pricelist.read(cr, SUPERUSER_ID, cmp_ids, ['currency_id'])
        return [data[0]['currency_id'][0]]
 
    
    def _exists_detail_lines_table(self, cr):
        sql = "select exists(select relname from pg_class where relname = 'df_contract_detail_line' and relkind='r')"
        cr.execute(sql)
        res = cr.fetchone()[0]
        return res
    
    def fields_get(self, cr, user, allfields=None, context=None, write_access=True):
        """ Return the definition of each field.

        The returned value is a dictionary (indiced by field name) of
        dictionaries. The _inherits'd fields are included. The string, help,
        and selection (if present) attributes are translated.

        :param cr: database cursor
        :param user: current user id
        :param fields: list of fields
        :param context: context arguments, like lang, time zone
        :return: dictionary of field dictionaries, each one describing a field of the business object
        :raise AccessError: * if user has no create/write rights on the requested object

        """
        if context is None:
            context = {}

        res = super(df_contract, self).fields_get(cr, user, allfields=allfields, context=context, write_access=write_access)

        map_order = {
            'initial_': "The Initial Quantity is the studied value of the lines of detail.", 
            'current_': "The Current Quantity is the initial quantity updated with the quantities of the Supplements that father modifies the amount of the Contract, be already of extension or reduction.", 
            'pending_': "The Hanging Quantity is what stays for hiring of the current quantity.",
            }
        
        fields = filter(lambda f: f.startswith(('initial_currency_amount', 'current_currency_amount', 'pending_currency_amount')), self._columns.keys())
        for f in fields:
            if f and f not in res:
                continue
            field_help = map_order[f[:8]]
            res[f]['help'] = _(field_help)
        return res

    def fields_view_get(self, cr, uid, view_id=None, view_type='form', context=None, toolbar=False, submenu=False):
        res = super(df_contract, self).fields_view_get(cr, uid, view_id, view_type, context, toolbar=toolbar, submenu=submenu)
        
        if res['type'] in ['form']:
            xml = ''
            start = 0
            map_order = {'initial_': '0', 'current_': '1', 'pending_': '2'}
            
            fields = filter(lambda f: f.startswith(('initial_currency_amount', 'current_currency_amount', 'pending_currency_amount')), self._columns.keys())
            fields = sorted(fields, key=lambda k: ''.join([k[24:], map_order[k[:8]]]))
            
            xfields = self.fields_get(cr, uid, None, context)
            
            if fields:
                res['arch'] = res['arch'].decode('utf-8')
                if res['type'] == 'form':
                    initial_amount_label = _("Initial Amount")
                    current_amount_label = _("Current Amount")
                    pending_amount_label = _("Pending Amount")
                    
                    xml += '<page string="' + _('Currency Amount') + '"><group colspan="4" col="6" >'
                    xml += '<separator colspan="2" string="%s"/><separator colspan="2" string="%s" /><separator colspan="2" string="%s" />' % (initial_amount_label,current_amount_label,pending_amount_label)
                
                for field in fields:
                    if res['arch'].find(field) == -1:
                        xml += '<field name="%s" %s readonly="1" modifiers="{&quot;readonly&quot;: true}" />' % (field, '' if res['type'] == 'form' else ''.join(['string="', field[:7].capitalize(), ' ', field[24:], '"']))
                        res['fields'][field] = xfields[field]
                
                if res['type'] == 'form':
                    xml += '</group></page>'
                    start = res['arch'].rfind('</notebook>')
                
                if start > 0:
                    res['arch'] = ''.join([res['arch'][:start], xml, res['arch'][start:]])

#        osv._logger.warn("Arch: %s", res['arch'])
        doc = etree.XML(res['arch'])
        for node in doc.xpath("//field[@name='payment_instrument']"):
            if 'cpurchases' in context:
                node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','debit')]")
            else:
                node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','credit')]")

        res['arch'] = etree.tostring(doc)
        res['arch'] = res['arch'].encode('utf-8')
        return res
    
    def onchange_supplement_amount(self, cr, uid, ids, supplement_amount, context=None):
        
        return {"value": {"supplement_validity": False}}

#    def onchange_detail_lines(self, cr, uid, ids, lines_ids, context=None):
#        res_users_obj = self.pool.get('res.users')
#        user = res_users_obj.browse(cr, uid, uid, context=context)
#         
#        if not context:
#            context = {}
#            context.update({'lang':user.context_lang})
#        
#        line_object = self.pool.get("df.contract.detail_line")
#        
#        lines_dic = {'product':[], 'analytic':[], 'company':}
#        for lineDef in lines_ids:
#            product_id = False
#            if lineDef[1] != False and lineDef[0] != 2:
#                #is a db line that is updating some of his fields
#                if lineDef[2] != False and 'line_product' in lineDef[2]:
#                    #is modifying the product
#                    product_id = lineDef[2]['line_product']
#                elif (lineDef[2] != False and 'line_product' not in lineDef[2]) or lineDef[2] == False:
#                    #is not modifying the product so load it from db.
#                    lineObj = line_object.browse(cr, uid, lineDef[1])
#                    product_id = lineObj.line_product.id
#                    account_analytic = lineObj.account_analytic_id.id
#                    company_id = lineObj.company_id.id
#            elif lineDef[1] == False:
#                #its a new line so get the product from the dic if there is one
#                if lineDef[2] != False and 'line_product' in lineDef[2]:
#                    product_id = lineDef[2]['line_product']
#                    account_analytic = lineDef[2]['account_analytic_id']
#                    company_id = lineDef[2]['company_id']
#                    
#            if product_id != False and product_id in lines_dic['product'] and account_analytic in lines_dic['analytic'] and company_id in lines_dic['company']:
#                raise osv.except_osv(_("Error"),_("Can't save two or more detail line with the same product, company and account analytic, please fix this in order to save"))
#            else:
#                if product_id != False:
#                    lines_dic['product'].update(product_id)
#                    lines_dic['analytic'].update(account_analytic)
#                    lines_dic['company'].update(company_id)
        
    def onchange_employee_id(self, cr, uid, ids, employee_id, context=None):
        employee_object = self.pool.get('hr.employee')
        
        res = {'value':{}}
        
        if employee_id:
            employee = employee_object.browse(cr, uid, employee_id)

            if employee and employee.job_id:
                res['value'].update({'employee_job_id': employee.job_id.id,
                                     'department_id': employee.department_id.id})
            
        return res
    
    def onchange_user_id(self, cr, uid, ids, user_id, context=None):
        employee_object = self.pool.get("hr.employee")
        employee_ids = employee_object.search(cr, uid, [('user_id','=','user_id')],0 , 1)
        res = {'value':{}}
        
        if employee_ids != False and len(employee_ids) > 0:
            res['value'].update({'employee_id': employee_ids[0]})
        return res
    
    def onchange_partner_id(self, cr, uid, ids, partner_id, bank_ids, context=None):
        res_partner_address_object = self.pool.get("res.partner.address")
        res_partner_bank_object = self.pool.get("res.partner.bank")
        res_partner_model = self.pool.get("res.partner")
        
        res = {"value":{}}
        
        if(partner_id):
            res_parter_address_id = res_partner_address_object.search(cr, uid, [('partner_id','=',partner_id)],0 , 1)
            if len(res_parter_address_id) >= 1:
                res['value'].update({'partner_address_id': res_parter_address_id[0]})
            
             
#        res_partner_bank_id = res_partner_bank_object.search(cr, uid, [('partner_id','=',partner_id)],0 , 1)
#        if len(res_partner_bank_id) >= 1:            
#            res['value'].update({'bank_ids': res_partner_bank_id[0]})               
        
        if len(bank_ids[0][2])>0:
            bank = res_partner_bank_object.browse(cr, uid, bank_ids[0][2][0])           
            if bank and bank.partner_id.id != partner_id:
                    res['value'].update({"bank_ids":False})
            
        if partner_id:
            partner_obj = res_partner_model.browse(cr, uid, partner_id, context)
            pricelist = None
            
            if partner_obj:
                if 'cpurchases' in context:
                    pricelist = partner_obj.property_product_pricelist_purchase.id
                    
                    
                elif 'csales' in context:
                    pricelist = partner_obj.property_product_pricelist.id                    
            
                if pricelist:
                    pricelist_object = self.pool.get("product.pricelist").browse(cr, uid, pricelist, context=context)
                    
                    currency_id = pricelist_object.currency_id.id
                    res['value'].update({'pricelist_id': pricelist})
                    res['value'].update({'currency_related': currency_id})
            
            
        
        return res
    
    def onchange_partner_address_id(self,cr, uid, ids, partner_address_id, context=None):
        
        res_partner_address_object = self.pool.get("res.partner.address")
        partner_address = res_partner_address_object.browse(cr, uid ,partner_address_id)
        
        res = {'value':{
                'title':False,
                'function': "",
                'street': "",
#                'number': "",
                'street2': "",
                'street3': "",
                'city': "",
                'country_id': False,
                'state_id': False,
                'municipality_id': False,
                'email_from':False,
                'zip':"",
                'phone':"",
                'phone2':"",
                'phone3':"",
                'mobile':"",
                'mobile2':"",
                'fax':"",
                'email_from':""}}
        
        if partner_address:
            res['value'].update({
                'title': partner_address.title.id,
                'function': partner_address.function,
                'street': partner_address.street,
#                'number': partner_address.number,
                'street2': partner_address.street2,
                'street3': partner_address.street3,
                'city': partner_address.city,
                'country_id': partner_address.country_id.id,
                'state_id': partner_address.state_id.id,
                'municipality_id': partner_address.municipality_id.id,
                'email_from':partner_address.email,
                'zip':partner_address.zip,
                'phone':partner_address.phone,
                'phone2':partner_address.phone2,
                'phone3':partner_address.phone3,
                'mobile':partner_address.mobile,
                'mobile2':partner_address.mobile2,
                'fax':partner_address.fax,
                'email_from':partner_address.email,
                
                })
        
        return res
    
    #Passed the contract_type and filing_date, the validity_date is calculated adding to the filing_date the number of days the contract_type
    #has
    def onchange_contract_type_id(self, cr, uid, ids, contract_type_id, filing_date, parent_id, context=None):
        vigency_days = timedelta(365)
        if not filing_date:
            filing_date = datetime.strftime(datetime.today(), '%Y-%m-%d')
        
        parent_contract = None
        if parent_id:
            parent_contract = self.browse(cr, uid, parent_id, context)
        
        if contract_type_id and filing_date:
            contract_type = self.pool.get('df.contract_config.contract_type').browse(cr, uid, contract_type_id, context=context)
            vigency_days = timedelta(contract_type.number_days and (int)(contract_type.number_days) or 365)
        
        start_date = datetime.strptime(filing_date, '%Y-%m-%d')
        vigency_date = datetime.strptime(filing_date, '%Y-%m-%d')
        vigency_date += vigency_days
        
        if parent_contract and parent_contract.current_date != False:
            parent_end_date = datetime.strptime(parent_contract.current_date, '%Y-%m-%d')
            parent_start_date = datetime.strptime(parent_contract.filing_date, '%Y-%m-%d')
            
            if start_date < parent_start_date:
                start_date = parent_start_date
            
            vigency_date = start_date + vigency_days
            
            if parent_end_date < vigency_date:
                vigency_date = parent_end_date
        
        return {'value': {'validity_date': vigency_date.strftime('%Y-%m-%d'), 'filing_date': start_date.strftime('%Y-%m-%d')}}

    def onchange_emission_date(self, cr, uid, ids, emission_date, state, context=None):

        if not emission_date:
            emission_date = datetime.strftime(datetime.today(), '%Y-%m-%d')

        if not state in ("approval",'active','cancel','done'):
            filing_date = emission_date
        else:
            filing_date = datetime.strftime(datetime.today(), '%Y-%m-%d')

        return {'value': {'filing_date': filing_date}}
    
    def onchange_validity_date(self, cr, uid, ids, supplement_validity, supplement_amount, validity_date, parent_id, context=None):
        
        if not validity_date:
            validity_date = datetime.strftime(datetime.today(), '%Y-%m-%d')
        
        end_date = datetime.strptime(validity_date, '%Y-%m-%d')
        
        if supplement_validity == True and parent_id != False:
            parent_contract = self.browse(cr, uid, parent_id, context)
            parent_end_date = datetime.strptime(parent_contract.current_date, '%Y-%m-%d')
            if (supplement_amount == "extension" and end_date < parent_end_date) or (supplement_amount == "reduction" and end_date > parent_end_date):
                end_date = parent_end_date
        return {'value': {'validity_date': end_date.strftime('%Y-%m-%d'),'current_date': end_date.strftime('%Y-%m-%d')}}
    
    
    #When user selects the parent contract, some fields are updated from the parent contact fields, the validity_date is calculated
    #passing the current value of filing_date field.
    def onchange_parent_id(self, cr, uid, ids, parent_id, filing_date,type, context=None):
        viewfields = {'value': {'sales': False, 'purchases': False, 'contract_type_id': None, 'partner_id': None, 'categ_id':None, 'commercial_ref':None,
                                                   'client_ref':None},
                      'context': {'lines_ids': {'sales': False, 'purchase': False}}}
        if parent_id:
            parent = self.browse(cr, uid, parent_id, context=context)
            if context == None:
                context = {}
            
            context.update({'parent_id': parent_id})
#            next_serie = self._serie_default(cr, uid, context=context)
            
            viewfields = {'value': {'sales': parent.sales, 'purchases': parent.purchases, 'contract_type_id': parent.contract_type_id.id,
                                    'categ_id':parent.categ_id.id, 'commercial_ref':parent.commercial_ref, 'client_ref':parent.client_ref, 'partner_id': parent.partner_id.id},
                          'context': {'lines_ids': {'sales': parent.sales, 'purchases': parent.purchases, 'partner_id': parent.partner_id.id}}}
            if type == 'supplement':
                viewfields['value'].update({'number':parent.number})
        
        viewfields['value'].update(self.onchange_contract_type_id(cr, uid, ids, viewfields['value']['contract_type_id'], filing_date, parent_id, context)['value'])
        
        
        return viewfields
    
    def case_approval(self, cr, uid, ids, *args):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=None)
        context = {}
        context.update({'lang':user.context_lang})

        data = {}
        contract = self.browse(cr, uid, ids[0], context)
#        
#        if contract.sales:
#            cr.execute("select MAX(filing_date) from df_contract where state = 'active' and sales = 'True'")
#            result_query = cr.fetchone()[0]        
#            
#            if (result_query!=None):
#                max_date = datetime.strptime(result_query, '%Y-%m-%d')        
#               
#                fi_date = datetime.strptime(contract.filing_date, '%Y-%m-%d')
#                if (result_query!=None):
#                    if(fi_date<max_date):
#                        raise osv.except_osv(_("Error"), _("The filing date of the contract must be greater than the filing date of the last active contract."))
#        
#        if contract.purchases:
#            cr.execute("select MAX(filing_date) from df_contract where state = 'active' and purchases = 'True' and partner_id = %d " % contract.partner_id.id)
#            result_query = cr.fetchone()[0]
#            
#            if (result_query!=None):
#                max_date = datetime.strptime(result_query, '%Y-%m-%d')
#                fi_date = datetime.strptime(contract.filing_date, '%Y-%m-%d')
#                if (result_query!=None):
#                    if(fi_date < max_date):
#                        raise osv.except_osv(_("Error"), _("The filing date of the contract must be greater than the filing date of the last active contract."))
#                
        if contract.state == 'proform':
            if contract.type == 'contract':
                message = _("The contract '%s' has been approved.") % contract.name
            elif contract.type == 'fcontract':
                message = _("The frame contract '%s' has been approved.") % contract.name
            else:
                message = _("The supplement '%s' has been approved.") % contract.name
            self.log(cr, uid, contract.id, message)
            cases = self.browse(cr, uid, ids)
            
            self.message_append(cr, uid, cases, message)
            
            l_type = contract.type
            type = None
                
            if contract.sales:
                if l_type == 'fcontract':
                    type = 'df.contract.frame.sales'
                elif l_type == 'contract':
                    type = 'df.contract.sales'
                data.update( { 'sales': contract.sales })
            
            if contract.purchases:                
                if l_type == 'fcontract':
                    type = 'df.contract.frame.purchase'
                elif l_type == 'contract':
                    type = 'df.contract.purchase'
                data.update( { 'purchases': contract.purchases } )
                
            seq = self.pool.get('ir.sequence').next_by_code(cr, uid, type)
            data.update( { 'number': seq } ) 
            
            
            next_serie = self._serie_default(cr, uid, contract, context=None)
            data.update( {'serie': next_serie })   

                     
            if l_type == 'supplement':
              
                data.update({'number':contract.number})
                                  
                sql = "select c.number, c.serie from df_contract as c where c.type = 'supplement' and c.id != %d " % contract.id
                cr.execute(sql)
                number_series = cr.fetchall()
                number_serie = (contract.number,next_serie)
                if number_serie in number_series:
                    return False
                                     
            data.update({'date_open': date.today().strftime('%Y-%m-%d %H:%M:%S'), 'state':'approval'})
            
            self.write(cr, uid, [contract.id], data)
        return True
    
    def case_close(self, cr, uid, ids, *args):
        for l in self.browse(cr, uid, ids):
            if l.state == 'active':
                if l.type == 'contract':
                    message = _("The contract '%s' has been closed.") % l.name
                elif l.type == 'fcontract':
                    message = _("The frame contract '%s' has been closed.") % l.name
                else:
                    message = _("The supplement '%s' has been closed.") % l.name
                self.log(cr, uid, l.id, message)
                data = {'date_closed': date.today().strftime('%Y-%m-%d %H:%M:%S'), 'state':'done'}
                self.write(cr, uid, [l.id], data)
        self.message_append(cr, uid, self.browse(cr,uid, ids), message)
        return True
    def case_cancel(self, cr, uid, ids, *args):
        for l in self.browse(cr, uid, ids):
            if l.state in ['active','approval','pending']:
                if l.type == 'contract':
                    message = _("The contract '%s' has been canceled.") % l.name
                elif l.type == 'fcontract':
                    message = _("The frame contract '%s' has been canceled.") % l.name
                else:
                    message = _("The supplement '%s' has been canceled.") % l.name
                self.log(cr, uid, l.id, message)
                data = {'state':'cancel'}
                self.write(cr, uid, [l.id], data)
        if message:
            self.message_append(cr, uid, self.browse(cr,uid, ids), message)
        return True
    def case_active(self, cr, uid, ids, *args):
        for l in self.browse(cr, uid, ids):
            if l.sales:
                cr.execute("select MAX(filing_date) from df_contract where state = 'active' and sales = 'True'")
                result_query = cr.fetchone()[0]        
                if (result_query!=None):
                    max_date = datetime.strptime(result_query, '%Y-%m-%d')        
                   
                    fi_date = datetime.strptime(l.filing_date, '%Y-%m-%d')
                    if (result_query!=None):
                        if(fi_date<max_date):
                            raise osv.except_osv(_("Error"), _("The filing date of the contract must be greater than the filing date of the last active contract."))
            if l.purchases:
                cr.execute("select MAX(filing_date) from df_contract where state = 'active' and purchases = 'True' and partner_id = %d " % l.partner_id.id)
                result_query = cr.fetchone()[0]
            
                if (result_query!=None):
                    max_date = datetime.strptime(result_query, '%Y-%m-%d')
                    fi_date = datetime.strptime(l.filing_date, '%Y-%m-%d')
                    if (result_query!=None):
                        if(fi_date < max_date):
                            raise osv.except_osv(_("Error"), _("The filing date of the contract must be greater than the filing date of the last active contract."))
                    
            if l.state == 'approval':
                
                start_date = datetime.strptime(l.filing_date, '%Y-%m-%d')
                end_date = datetime.strptime(l.current_date, '%Y-%m-%d')
                today = datetime.today()
                if end_date < today:
                    raise osv.except_osv(_("Error"), _("Can't active the contract '%s', the end date %s has already passed, cancel it and create a new one") % (l.name, l.current_date))
                
                if l.type == 'contract':
                    message = _("The contract '%s' has been actived.") % l.name
                elif l.type == 'fcontract':
                    message = _("The frame contract '%s' has been actived.") % l.name
                else:
                    if l.parent_id and l.supplement_amount != 'execution' and l.supplement_validity == True:
                        msg = _("The current date of parent contract '%s' has been update to %s from the activation of supplement '%s'") % (l.parent_id.name , l.current_date , l.name)
                        self.log(cr, uid, l.id, msg)
                        cases = self.browse(cr, uid, ids)
                        self.message_append(cr, uid, cases, msg)
                        self.write(cr, uid, [l.parent_id.id], {'current_date': l.current_date})
                    
                    message = _("The supplement '%s' has been actived.") % l.name
                self.log(cr, uid, l.id, message)
                cases = self.browse(cr, uid, ids)
                self.message_append(cr, uid, cases, message)
                data = {'date_open': date.today().strftime('%Y-%m-%d %H:%M:%S'), 'state':'active'}
                self.write(cr, uid, [l.id], data)
        return True
        
    def case_save(self, cr, uid, ids, *args):
        return {'type':'ir.actions.act_window_close'}
    
    def case_open(self, cr, uid, ids, *args):
        
        for l in self.browse(cr, uid, ids):
            
            if l.state == 'draft' or l.state == 'pending':
                if l.type == 'contract':
                    if len(l.lines_ids) == 0:
                        message = _("Could not open in proform, the contract must have at least one detail line")
                        raise osv.except_osv(_("Error"), message)
                    else:
                        message = _("The contract '%s' has been opened.") % l.name
                elif l.type == 'fcontract':
                    message = _("The frame contract '%s' has been opened.") % l.name
                else:
                    if len(l.lines_ids) == 0:
                        message = _("Could not open in proform, the supplement must have at least one detail line")
                        raise osv.except_osv(_("Error"), message)
                    else:
                        message = _("The supplement '%s' has been opened.") % l.name
                self.log(cr, uid, l.id, message)
                cases = self.browse(cr, uid, ids)
                self.message_append(cr, uid, cases, message)
                data = {'date_open': date.today().strftime('%Y-%m-%d %H:%M:%S'), 'state':'proform'}
                self.write(cr, uid, [l.id], data)
        return True
    def _validate_dates(self, cr, uid, contract_name, parent_contract_name, start_date, end_date, parent_start_date, parent_end_date, is_extension=False, is_reduction=False,context=None):
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
         
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
            
        if start_date > end_date:
            raise osv.except_osv(_('Error'),
                    _("Date errors in contract '%s'; the start date must be greater than the end date.") % contract_name)
        elif parent_start_date and parent_start_date != False and start_date < parent_start_date:
            raise osv.except_osv(_('Error'),
                    _("Date errors in contract '%s'; the start date %s must be greater than the parent contract '%s' start date %s.") % (contract_name, start_date.strftime('%Y-%m-%d'), parent_contract_name, parent_start_date.strftime('%Y-%m-%d')))
        elif parent_end_date and parent_end_date != False and start_date > parent_end_date:
             raise osv.except_osv(_('Error'),
                    _("Date errors in contract '%s'; the start date %s must be lower or equal than the parent contract '%s' end date %s.") % (contract_name, start_date.strftime('%Y-%m-%d'), parent_contract_name, parent_end_date.strftime('%Y-%m-%d')))
        
        elif parent_end_date and parent_end_date != False and end_date > parent_end_date and is_extension == False:
            raise osv.except_osv(_('Error'),
                    _("Date errors in contract '%s'; the end date %s must be lower than the parent contract '%s' end date %s. ") % (contract_name, end_date.strftime('%Y-%m-%d'), parent_contract_name, parent_end_date.strftime('%Y-%m-%d')))
        elif parent_end_date and parent_end_date != False and end_date > parent_end_date and is_reduction == True:
            raise osv.except_osv(_('Error'),
                    _("Date errors in contract '%s'; the end date %s must be lower than the parent contract '%s' end date %s. ") % (contract_name, end_date.strftime('%Y-%m-%d'), parent_contract_name, parent_end_date.strftime('%Y-%m-%d')))
        
    
    #Override write to save readonly fields that was changed by changing the parent contract

    def write(self, cr, uid, ids, vals, context=None):
        
        if not ids:
            return True
        
        if isinstance(ids, (int, long)):
            ids = [ids]
        
        if not context:
            context = {}
        
        validate_dates = None
        start_date = None
        end_date = None
        parent_start_date = None
        parent_end_date = None
        contract_name = None
        parent_contract_name = None
        parent_contract_obj = None
        supplement_validity = None
        supplement_amount = None
        #loading values from changes ones or from db
        contract = self.browse(cr, uid, ids[0], context)
        contract_name = contract.name
        #res_partner_address_object = self.pool.get("res.partner.address")
        
        errorMsg = {
                    'contract':_('Could not save contract %s, there is a diference of the import with the parent contract in %s %s'),
                    'execution':_('Could not save supplement %s, there is a diference of the import with parent contract in %s %s'),
                    'extension':_('Could not extend with the supplement %s, overload the import of the parent contract in %s %s'),
                    'reduction':_('Could not reduce with the supplement %s, overload the permited amount in the parent contract in %s %s')}
        
        ################################################################################################### 
        if 'employee_id' in vals:
            employee_object = self.pool.get('hr.employee')
            employee = employee_object.browse(cr, uid, vals['employee_id'])
            vals.update({'employee_job_id':employee.job_id.id,
                         'department_id': employee.department_id.id})
        
        if 'csales' in context:
            vals.update({'sales': context.get('csales')})
        if 'cpurchases' in context:
            vals.update({'purchases': context.get('cpurchases')})
        
#        if 'partner_address_id' in vals:
#            partner_addressalidity_date = res_partner_address_object.browse(cr, uid ,vals.get('partner_address_id'))
#            vals.update({
#                'function': partner_address.function,
#                'street': partner_address.street,
#                'street2': partner_address.street2,
#                'city': partner_address.city,
#                'country_id': partner_address.country_id.id,
#                'email_from':partner_address.email,
#                'phone':partner_address.phone})
    ###################################################################################################     
        if 'parent_id' in vals and vals.get('parent_id') != False:
            parent_contract_obj = self.browse(cr, uid, vals.get('parent_id'), context)
        elif contract.parent_id:
            parent_contract_obj = contract.parent_id
    ###################################################################################################     
        if parent_contract_obj and 'supplement_validity' in vals and vals.get('supplement_validity') == True:
            for splto in parent_contract_obj.supplement_ids:
                        if splto.state != 'active' and splto.state != 'closed' and splto.id != contract.id:
                            if splto.supplement_validity == True:
                                raise osv.except_osv(_("Error"), _("The supplement '%s' is in state %s and is modifying the end date of the parent contract '%s', so your supplement can't modify the same date at the same time, please active that supplement in order to create this one with the current settings") % (splto.name, splto.state, parent_contract_obj.name))
        
        if 'supplement_validity' in vals:
            supplement_validity = vals.get('supplement_validity')
        else:
            supplement_validity = contract.supplement_validity
        
        if 'supplement_amount' in vals:
            supplement_amount = vals.get('supplement_amount')
        else:
            supplement_amount = contract.supplement_amount
        
        
        if 'filing_date' in vals or 'validity_date' in vals:
            validate_dates = True
            if 'filing_date' in vals:
                start_date = datetime.strptime(vals.get('filing_date'), '%Y-%m-%d')
                if contract.state == 'approval':
                    result = self.onchange_contract_type_id(cr, uid, ids, contract.contract_type_id.id, vals['filing_date'], contract.parent_id.id, context)
                    vals.update({'validity_date': result['value']['validity_date']})
            else:
                start_date = datetime.strptime(contract.filing_date, '%Y-%m-%d')
            
            if 'validity_date' in vals:
                end_date = datetime.strptime(vals.get('validity_date'), '%Y-%m-%d')
            else:
                end_date = datetime.strptime(contract.current_date, '%Y-%m-%d')
        
        if parent_contract_obj:
            parent_start_date = datetime.strptime(parent_contract_obj.filing_date, '%Y-%m-%d')
            parent_end_date = datetime.strptime(parent_contract_obj.current_date, '%Y-%m-%d')
            if supplement_validity == True:
                parent_end_date = end_date
            elif supplement_validity == False:
                end_date = parent_end_date
                vals.update({'validity_date': end_date.strftime('%Y-%m-%d')})
      ###################################################################################################   
        
        if 'parent_id' in vals and vals.get('parent_id') != False:
            
            parent_contract = parent_contract_obj
            
            vals.update({"contract_type_id":parent_contract.contract_type_id.id})
            vals.update({"partner_id":parent_contract.partner_id.id})
            vals.update({"categ_id":parent_contract.categ_id.id})
            vals.update({"commercial_ref":parent_contract.commercial_ref})
            vals.update({"client_ref":parent_contract.commercial_ref})
            vals.update({'number':parent_contract.number})
      ###################################################################################################   
        if 'validity_date' in vals:
            vals.update({'current_date': vals.get('validity_date')})
        
        if validate_dates == True:
            self._validate_dates(cr, uid,contract.name, parent_contract_name, start_date, end_date, parent_start_date, parent_end_date)
        
        ################################################################################################### 
        res = super(df_contract, self).write(cr, uid, ids, vals, context)
        
        current_contract = self.browse(cr, uid, ids[0])
        
        if(current_contract.lines_ids):
            for line in current_contract.lines_ids:
                if(line.start_date):
                    if current_contract.emission_date > line.start_date or current_contract.validity_date < line.start_date or current_contract.filing_date > line.start_date:
                        message = _("Error! The projection date in the line can not be greater than signature date or less than due date of the contract.")
                        raise osv.except_osv(_("Error"), message)
         
         ####################################################################################################
        
#        self._validate_detail_lines_duplicates(current_contract.lines_ids)
        if current_contract.parent_id:
            parent_contract = current_contract.parent_id
            currencies = self._contract_currencies(cr)
            msgType = 'contract'
            if current_contract.type == 'supplement':
                msgType = current_contract.supplement_amount
        ###################################################################################################       
                parent_ctto = [l for l in parent_contract.lines_ids]
                if current_contract.supplement_amount == 'reduction' or current_contract.supplement_amount == 'execution':
                    products = [line.line_product.id for line in parent_ctto]
                    for line in current_contract.lines_ids:
                        if line.line_product.id not in products:
                           raise osv.except_osv(_("Error"), _("It is necessary to eliminate the product '%s' of the line of detail of the supplement '%s' because father does not belong to the line of details of the contract '%s'.") % (line.line_product.name,current_contract.name,parent_contract.number))      
        ################################################################################################### 
            for currency_id in currencies:
                currency = self.pool.get("res.currency").browse(cr, uid, currency_id)
                field = "pending_currency_amount_" + currency.name
                
#                if hasattr(parent_contract, field) and float(parent_contract.import_amount.split(' ')[0]) > 0:
                if hasattr(parent_contract, field) and parent_contract.import_amount > 0.0:
                    
#                    parent_result = getattr(parent_contract, field)
                    parent_result = _pending_currency_amount(self, cr, uid, [parent_contract.id], "", {"currency_id": currency_id}, context, False)[parent_contract.id]
                    
                    if parent_contract.parent_id:
                        #grand_parent_result = getattr(parent_contract.parent_id, field)
                        grand_parent_result = _pending_currency_amount(self, cr, uid, [parent_contract.parent_id.id], "", {"currency_id": currency_id}, context, False)[parent_contract.parent_id.id]
                        if grand_parent_result < 0:
                            raise osv.except_osv(_('Error'), errorMsg.get(msgType) % (current_contract.name, grand_parent_result * -1, currency.name))
                    if parent_result < 0:
                        raise osv.except_osv(_('Error'), errorMsg.get(msgType) % (current_contract.name, parent_result * -1, currency.name))
     ################################################################################################### 
#        
#        if(current_contract.parent_id):
#            parent_contract = current_contract.parent_id
#            supplement = self.browse(cr, uid, ids[0], context)
#            if supplement.type == 'supplement':
#                parent_ctto = [l for l in parent_contract.lines_ids]
#                if supplement.supplement_amount == 'reduction' or supplement.supplement_amount == 'execution':
#                    products = [line.line_product.id for line in parent_ctto]
#                    for line in supplement.lines_ids:
#                        if line.line_product.id not in products:
#                           raise osv.except_osv(_("Error"), _("It is necessary to eliminate the product '%s' of the line of detail of the supplement '%s' because father does not belong to the line of details of the contract '%s'.") % (line.line_product.name,supplement.name,parent_contract.number))      
#        
            ####################################################################################################
        
            
        return res




    def _validate_detail_lines_duplicates(self,cr, uid, lines, context=None):
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
         
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
        products = []
        
        for line in lines:
            prd={'product_id':line.line_product.id,'account_analytic_id':line.account_analytic_id.id,'company_id':line.company_id.id,'start_date':line.start_date}
            if prd in products:
                raise osv.except_osv(_("Error"), _("Can't save two or more detail line with the same product, the product '%s' is repeated, fix this in order to save") % line.line_product.name)
            elif line.line_product.id != False and line.line_product.id != None:
                products.append(prd)

        return True
    
#    def _validate_price(self, cr, uid, ids, lines, context=None):
#        res_users_obj = self.pool.get('res.users')
#        user = res_users_obj.browse(cr, uid, uid, context=context)
#        
#        #        lines = self.browse(cr, uid, ids, context)
#        
#        for line in lines: 
#            product_product = self.pool.get('product.product')
#            product = product_product.browse(cr, uid, line.line_product.id, context)                   
#            if (product.standard_price) and (line.price < product.standard_price):
#                message = _("The selling price %s for product %s must be greater than the cost price %s.") % (line.price,product.name,product.standard_price)
#                self.log(cr, uid, user.id, message)
#                self.message_append(cr, uid, [user], message)
#                
#                return {'type':'ir.actions.act_window_close'}
#                
##                raise osv.except_osv(_('Error'),
##                    _("The selling price %s for product %s must be greater than the cost price %s.") % (line.price,product.name,product.standard_price))
##                
    
    def create(self, cr, uid, vals, context=None):
        if 'filing_date' in vals:
            start_date = datetime.strptime(vals.get('filing_date'), '%Y-%m-%d')
            
        end_date = False
        type = None
        
        if 'csales' in context:
            vals.update({'sales': context.get('csales')})            
                    
        if 'cpurchases' in context:
            vals.update({'purchases': context.get('cpurchases')})            
            
        if 'validity_date' in vals and vals.get('validity_date') != False:
            end_date = datetime.strptime(vals.get('validity_date'), '%Y-%m-%d')
        
        if 'employee_id' in vals and vals['employee_id']:
            employee_object = self.pool.get('hr.employee')
            employee = employee_object.browse(cr, uid, vals['employee_id'])

            if employee.job_id:
                vals.update({'employee_job_id': employee.job_id.id})

            vals.update({'department_id': employee.department_id.id})
               
        parent_start_date = False
        parent_end_date = False
        parent_contract_name = False
        is_extension = False
        is_reduction = False
        errorMsg = {
                    'contract':_('Could not save contract %s, there is a diference of the import with the parent contract in %s %s'),
                    'execution':_('Could not save supplement %s, there is a diference of the import with parent contract in %s %s'),
                    'extension':_('Could not extend with the supplement %s, overload the import of the parent contract in %s %s'),
                    'reduction':_('Could not reduce with the supplement %s, overload the permited amount in the parent contract in %s %s')}
        
        res_partner_address_object = self.pool.get("res.partner.address")
        
        if 'parent_id' in vals and vals.get('parent_id') != False:
            parent_id = vals.get('parent_id')
            if not parent_id == False:
                parent_contract = self.browse(cr, uid, parent_id)
                
                #updating parent values to validate dates later
                parent_start_date = datetime.strptime(parent_contract.filing_date, '%Y-%m-%d')
                parent_end_date = datetime.strptime(parent_contract.current_date, '%Y-%m-%d')
                parent_contract_name = parent_contract.name
                if 'type' in vals and vals.get('type') == 'supplement':
                    vals.update({'number':parent_contract.number})
                
                #updating child values from parent values
                vals.update({"contract_type_id":parent_contract.contract_type_id.id, "partner_id":parent_contract.partner_id.id,
                             "categ_id":parent_contract.categ_id.id, "commercial_ref":parent_contract.commercial_ref, "client_ref":parent_contract.commercial_ref})
                #if we are not extending or reducing the contract end date then add the end_date value from the parent because is read only
                #in the interface and was not sent in vals
                if ('supplement_validity' in vals and vals.get('supplement_validity') == False) or not 'supplement_validity' in vals:
                    vals.update({'validity_date':parent_contract.validity_date})
                    end_date = datetime.strptime(vals.get('validity_date'), '%Y-%m-%d')
                #if we are extending/reducing a contract end_date then update the future parent end date so validation can pass successful
                if ('supplement_validity' in vals and vals.get('supplement_validity') == True) and 'supplement_amount' in vals and vals.get('supplement_amount') in ['extension', 'reduction']:
                    #validating that there is no other supplement inactive and not closed that changes the parent contract end_date
                    for splto in parent_contract.supplement_ids:
                        if splto.state != 'active' and splto.state != 'closed':
                            if splto.supplement_validity == True:
                                raise osv.except_osv(_("Error"), _("The supplement '%s' is in state %s and is modifying the end date of the parent contract '%s', so your supplement can't modify the same date at the same time, please active that supplement in order to create this one with the current settings") % (splto.name, splto.state, parent_contract.name))
                    
                    if vals.get('supplement_amount') == 'extension':
                        is_extension = True
                    elif vals.get('supplement_amount') == 'reduction':
                        is_reduction = True
                
                if(parent_contract):
                    if vals.get('type') == 'supplement':
                        parent_ctto = [l for l in parent_contract.lines_ids]
                        if vals.get('supplement_amount') == 'reduction' or vals.get('supplement_amount') == 'execution':
                            products = [line.line_product.id for line in parent_ctto]
                            for line in vals['lines_ids']:
                                if line[2]['line_product'] not in products:
                                    p = self.pool.get('product.product').browse(cr,uid,line[2]['line_product'],context=context)
                                    raise osv.except_osv(_("Error"), _("It is necessary to eliminate the product '%s' of the line of detail of the procurement document '%s' because father does not belong to the line of details of the contract '%s'.") % (p.name,vals['name'],parent_contract.number))      
                
        #update the current date with already calculated end_date
        vals.update({'current_date': end_date.strftime('%Y-%m-%d')})
        
        #call validate dates so the dates gets validated
        self._validate_dates(cr, uid,vals.get('name'), parent_contract_name, start_date, end_date, parent_start_date, parent_end_date, is_extension, is_reduction)
        
        #save the new contract
        res = super(df_contract, self).create(cr, uid, vals, context)
        
        new_contract = self.browse(cr, uid, res)
        
#        self._validate_detail_lines_duplicates(cr, uid,new_contract.lines_ids)
#        self._validate_price(cr, uid,vals,new_contract.lines_ids)
        
        #validate after saving that the imports are right, otherwise raise an error, that will stop 
        #the transaction process and show an error message to the user
        
        if 'parent_id' in vals and vals.get('parent_id') != False:
            msgType = 'contract'
            if vals.get('type') == 'supplement':
                msgType = vals.get('supplement_amount')
            
            current_contract = self.browse(cr, uid, res)
            
            parent_contract = self.browse(cr, uid, vals.get('parent_id'))
            
            currencies = self._contract_currencies(cr)
            
            for currency_id in currencies:
                
                currency = self.pool.get("res.currency").browse(cr, uid, currency_id)
                field = "pending_currency_amount_" + currency.name
                
                if hasattr(parent_contract, field) and parent_contract.import_amount > 0.0:
#                if hasattr(parent_contract, field) and float(parent_contract.import_amount.split(' ')[0]) > 0:
                    #parent_result = getattr(parent_contract, field)
                    parent_result = _pending_currency_amount(self, cr, uid, [parent_contract.id], "", {"currency_id": currency_id}, context, False)[parent_contract.id]
                    if parent_contract.parent_id:
                        #grand_parent_result = getattr(parent_contract.parent_id, field)
                        grand_parent_result = _pending_currency_amount(self, cr, uid, [parent_contract.parent_id.id], "", {"currency_id": currency_id}, context, False)[parent_contract.parent_id.id]
                        if grand_parent_result < 0:
                            raise osv.except_osv(_('Error'), errorMsg.get(msgType) % (current_contract.name, grand_parent_result * -1, currency.name))
                                
                    if parent_result < 0:
                        raise osv.except_osv(_('Error'), errorMsg.get(msgType) % (current_contract.name, parent_result * -1, currency.name))
            
        return res
    
    def unlink(self, cr, uid, ids, context=None):
        for contract in self.browse(cr, uid, ids, context):
            if (contract.state != 'draft'):
                raise osv.except_osv(_('Error'),
                    _("You cannot delete contract; it must be in state 'Draft' to be deleted. If you want you cant cancel this contract and then delete it."))
            else:
                line_ids = map(lambda line: line.id, contract.lines_ids)
                self.pool.get('df.contract.detail_line').unlink(cr, uid, line_ids, context)
        
        return super(osv.osv, self).unlink(cr, uid, ids, context)
    
    def _employee_default(self, cr, uid, ids, context=None):
        
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
         
        if not context:
            context = {}
            context.update({'lang':user.context_lang})
        
        employee_object = self.pool.get("hr.employee")
        employee_id = employee_object.search(cr, uid, [('user_id','=',uid)],0,1)
        
        if len(employee_id) >= 1:
            return employee_id[0]
        else:
#            raise osv.except_osv(_('Warning'),
#                    _("You need to contact your administrator to associate the user to an employee."))
            return False
        
    def _employee_job_default(self, cr, uid, ids, context=None):
        employee_id = self._employee_default(cr, uid, ids, context=context)
        employee_object = self.pool.get("hr.employee")
        
        if employee_id:
            employee = employee_object.browse(cr, uid, employee_id)
            return employee.job_id.id if employee.job_id else False
        else:
            return False
    
    def _department_default(self, cr, uid, context=None):
        
        user_object = self.pool.get("res.users")
        user = user_object.browse(cr,uid, uid)
        if user.context_department_id:
            return user.context_department_id.id
        else:
            return False
        
    def _serie_default(self,cr, uid, l, context=None):
        
        max = 0
        if l.type == 'supplement':
            if 'parent_id' not in l:
                max = 1
            else:
                sql = "select c.serie from df_contract as c "
                
                if 'parent_id' in l:
                    sql = sql + " where c.parent_id = '%d'" % l['parent_id']
                
                cr.execute(sql)
                numbers = map(lambda data: data[0], cr.fetchall())
                numbers.sort()
                if len(numbers) == 0:
                    max = 1
                else:
                    max = numbers[len(numbers)-1] + 1
        
        return max
        
#    def _serie_default(self,cr, uid, l, context=None):
#        
#        max = 0
#        if context and 'type' in context and context.get('type') == 'supplement':
#            if 'parent_id' not in context:
#                max = 1
#            else:
#                sql = "select c.serie from df_contract as c "
#                
#                if 'parent_id' in context:
#                    sql = sql + " where c.parent_id = '%d'" % context['parent_id']
#                
#                cr.execute(sql)
#                numbers = map(lambda data: data[0], cr.fetchall())
#                numbers.sort()
#                if len(numbers) == 0:
#                    max = 1
#                else:
#                    max = numbers[len(numbers)-1] + 1
#        
#        return max
    
#    def _number_default(self, cr, uid, context=None):
#        return 'CT' + date.today().strftime("%Y")
    
    def _check_number(self, cr, uid, ids):
        
        if len(ids) > 0:
            
            contract = self.browse(cr, uid, ids[0])
            if contract.type != 'supplement' and contract.state not in ['draft', 'proform', 'pending']:
                if contract.sales:
                    sql = "select c.number, c.serie from df_contract as c where c.type != 'supplement' and c.id != %d" % ids[0]
                    cr.execute(sql)
                    number_series = cr.fetchall()
                    numbers = map(lambda data: data[0], number_series)
                    if contract.number in numbers:
                        return False
                if contract.purchases: 
                    sql = "select c.number, c.serie from df_contract as c where c.type != 'supplement' and c.id != %d and c.partner_id = %d" % (ids[0],contract.partner_id.id)
                    cr.execute(sql)
                    number_series = cr.fetchall()
                    numbers = map(lambda data: data[0], number_series)
                    if contract.number in numbers :
                        return False  
#            elif contract.type == 'supplement':
#                sql = "select c.number, c.serie from df_contract as c where c.type = 'supplement' and c.id != %d " % ids[0]
#                cr.execute(sql)
#                number_series = cr.fetchall()
#                number_serie = (contract.number,contract.serie)
#                if number_serie in number_series:
#                    return False
        
        return True
    
    def _check_validity_date(self, cr, uid, ids, context=None):
        for contract in self.browse(cr, uid, ids,context):
            if(contract.validity_date):
                if contract.validity_date >=contract.filing_date and contract.validity_date >= contract.emission_date:
                    return True
                else:
                    return False
                
        return True
    
                 
#    _sql_constraints = [('number', 'unique (number)', 'The contract number must be unique !')]

    _constraints = [(_check_number,'The contract number or the combination of number and serie must be unique!',[]),
                    (_check_validity_date, _("Error! The date of term of the contract cannot be a minor that either the date of signature or the date of issue."),['validity_date'])
                    ]

    _defaults = {
        'type': lambda self, cr, uid, context : context['type'] if context and 'type' in context else 'contract',
        'filing_date': lambda *a: date.today().strftime('%Y-%m-%d'),
        'sales': lambda self, cr, uid, context : context['csales'] if context and 'csales' in context else False,        
        'purchases': lambda self, cr, uid, context : context['cpurchases'] if context and 'cpurchases' in context else False,
        'parent_id': lambda self, cr, uid, context : context['parent_id'] if context and 'parent_id' in context else False,
        'employee_id': _employee_default,
        'department_id':_department_default,
        'employee_job_id': _employee_job_default,
        'company_id': lambda s, cr, uid, c: s.pool.get('res.company')._company_default_get(cr, uid, 'account.account', context=c),
#        'serie':_serie_default,
        'number': False,
        'serie': False,
        'emission_date': lambda *a: date.today().strftime('%Y-%m-%d'),
#        'number':_number_default
#        'pricelist_id': lambda self, cr, uid, context: context.get('cpurchase', False) and context.get('partner_id', False) and self.pool.get('res.partner').browse(cr, uid, context['partner_id']).property_product_pricelist_purchase.id
#                                                        | context.get('csales', False) and context.get('partner_id', False) and self.pool.get('res.partner').browse(cr, uid, context['partner_id']).property_product_pricelist.id,
        
        }

df_contract()

class df_contract_supplement(osv.osv):
    """ Supplement """
    _name = "df.contract"
    _description = "Supplement "
    _inherit = 'df.contract'
    _columns = {
        'supplement_validity': fields.boolean('Update Validity Date', help="Update Parent Validity Date"),
        'supplement_amount': fields.selection([
                ('execution', 'Execution'),
                ('extension', 'Extension'),
                ('reduction', 'Reduction'),
            ], 'Supplement Contract Amount', required=True),
    }
    
    _defaults = {
                 'supplement_amount':'execution'}

df_contract_supplement()

class df_crm_case_categ(osv.osv):
    " CRM CASE EXTEND"
    _name = "crm.case.categ"
    _inherit = "crm.case.categ"
    _description = "CRM Case Category Extend"
    _sql_constraints = [('section_id', 'unique (section_id)', 'The section must be unique!')]
    
    
    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if context == None:
            context = {}
        default_state = context.get('default_state', None)       
        if view_type == 'form':
            return _('Case Category') if default_state else _('Category')
        elif view_type == 'tree':
            return _('Case Category') if default_state else _('Categories')           
        return False
    
    def _check_name(self, cr, uid, ids):
        
        if len(ids) > 0:
            
            case = self.browse(cr, uid, ids[0])
            sql = "select c.name from crm_case_categ as c where c.id != %d" % ids[0]
            cr.execute(sql)
            names = cr.fetchall()
            str_names = map(lambda data: data[0], names)
            if case.name in str_names:
                return False
        
        return True
    
    _constraints = [(_check_name,'The name of the case must be unique!',[])]
    
df_crm_case_categ()



class res_partner(osv.osv):

    _inherit = 'res.partner'

    def unlink(self, cursor, user, ids, context=None):

        
        parnter_id = self.pool.get('df.contract').search(cursor, user, [('partner_id', 'in', ids)])

        
        if parnter_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a partner which is assigned to document contract'))

        return super(res_partner,self).unlink(cursor, user, ids, context=context)
    
res_partner()


class res_partner_address(osv.osv):

    _inherit = 'res.partner.address'

    def unlink(self, cursor, user, ids, context=None):

        contact_id = self.pool.get('df.contract').search(cursor, user, [('partner_address_id', 'in', ids) ])

        if contact_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a contact which is assigned to document contract.'))

        return super(res_partner_address,self).unlink(cursor, user, ids, context=context)
    
res_partner_address()

class comercial_user(osv.osv):
    _inherit = 'res.users'
    
    def unlink(self, cursor, user, ids, context=None):

        comercial_id = self.pool.get('df.contract').search(cursor, user, [('user_id', 'in', ids)])

        if comercial_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a comercial which is assigned to document contract.'))

        return super(comercial_user,self).unlink(cursor, user, ids, context=context)
    
comercial_user()

class product_product(osv.osv):
    _inherit = 'product.product'

    def unlink(self, cursor, user, ids, context=None):

        product_id = self.pool.get('df.contract.detail_line').search(cursor, user, [('line_product', 'in', ids)])

        if product_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a product which is assigned to detail line or document contract.'))

        return super(product_product,self).unlink(cursor, user, ids, context=context)
    
product_product()


class account_analytic_account(osv.osv):
    _inherit = 'account.analytic.account'
    _description = 'Analytic Account'

    def unlink(self, cursor, user, ids, context=None):

        analytic_line_id = self.pool.get('df.contract.detail_line').search(cursor, user, [('account_analytic_id', 'in', ids)])
        analytic_id = self.pool.get('df.contract').search(cursor, user, [('account_analytic_id', 'in', ids)])

        if analytic_line_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a analytic account which is assigned to detail line or document contract.'))
        if analytic_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a analytic account which is assigned to document contract.'))

        return super(account_analytic_account,self).unlink(cursor, user, ids, context=context)
    
account_analytic_account()

class product_pricelist(osv.osv):
    _inherit = 'product.pricelist'
    
    def unlink(self, cursor, user, ids, context=None):

        pricelist_id = self.pool.get('df.contract').search(cursor, user, [('pricelist_id', 'in', ids)])

        if pricelist_id:
            raise osv.except_osv(_('Invalid action !'), _('You cannot delete a price list which is assigned to document contract.'))
        
        return super(product_pricelist,self).unlink(cursor, user, ids, context=context)
    
   
        
    
    def name_search(self, cr, user, name, args=None, operator='ilike', context=None, limit=None):
        if not context:
            context = {}
            context.update({'lang':user.context_lang})

        if context.get('csales', False):
            
            domain = []
            current_objs = self.search(cr, user, [('type','=','sale')])
            for current in self.browse(cr, user, current_objs, context):
                domain.append((current.id, current.name))
            return domain
        
        if context.get('cpurchases', False):
            
            domain = []
            current_objs = self.search(cr, user, [('type','=','purchase')])
            for current in self.browse(cr, user, current_objs, context):
                domain.append((current.id, current.name))
            return domain
        return super(product_pricelist, self).name_search(cr, user, name, args, operator, context, limit)
    
    

    def search(self, cr, uid, ids, offset=0, limit=2, order=None,context=None, count=False):

        if not context:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context=context)
            context.update({'lang': user.context_lang})

        if context.get('cpurchases', False):
            
            domain = []
            current_objs = self.search(cr, uid, [('type','=','purchase')])
            for id in current_objs:
                domain.append(id)
            return domain
        
        if context.get('csales', False):
            
            domain = []
            current_objs = self.search(cr, uid, [('type','=','sale')])
            for id in current_objs:
                domain.append(id)
            return domain
        return super(product_pricelist, self).search( cr, uid, ids, offset, limit, order, context, count)
    
  
product_pricelist()

