from datetime import date, time, datetime, timedelta
from osv import osv, fields
import re
import crm
import time
from tools.translate import _
from mail.mail_message import to_email
from openerp.addons.crm.crm import crm_case

class df_crm_phonecall(crm_case, osv.osv):
    _name = 'crm.phonecall'
    _inherit = ['mail.thread','crm.phonecall']
    
    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if context == None:
            context = {}
        default_state = context.get('default_state', None)       
        if view_type == 'form':
            return _('Scheduled Call') if default_state else _('Logged Call')
        elif view_type == 'tree':
            return _('Scheduled Calls') if default_state else _('Logged Calls')            
        return False
    
df_crm_phonecall()    

class df_crm(osv.osv):
    """ CRM Lead Case """
    _name = "crm.lead"
    _description = "Lead/Opportunity"
    _inherit = 'crm.lead'

    def _two_months_before_date(self, cr, uid, ids, field_name, args, context=None):
        """
        return two months before the date
        """
        result = {}
        t=date.today() - timedelta(days=60)
        d=timedelta(days=60)

        for id in ids:
            result[id] = t.strftime('%Y-%m-%d')
        return result
    
    def _name_get_full(self, cr, uid, ids, prop, unknow_none,
                                context={}):
        result = {}
        for rec in self.browse(cr, uid, ids, context=context):
            result[rec.id] = (rec.last_name or '') + ' ' +\
                                (rec.first_name or '')
        return result

    _columns = {
        
        'contact_name': fields.function(_name_get_full, string='Name', size=64, type="char", store=True),
        'partner_name': fields.char("Customer Name", size=64,help='The name Partner Customer', select=1),
        'first_name': fields.char('First name', size=64),
        'last_name': fields.char('Last name', size=64),
        'name': fields.char('Name', size=60, select=1),
        'partner_id': fields.many2one('res.partner', 'Partner',domain=[('customer', '=', 'True')],ondelete='set null',
            select=True, help="Optional linked partner, usually after conversion of the lead"),
     
        'two_months_before_date': fields.function(_two_months_before_date, type='datetime', string='Two months before date', method=True),
        
        'mobile2':
            fields.char('Mobile 2', size=64),
                
        'phone2':
            fields.char('Phone 2', size=64),
        'phone3':
            fields.char('Phone 3', size=64),
        'website':
            fields.char('Website', size=256),
            
        'number': fields.char('Number', size=128),
        'street3': fields.char('Street 3', size=128),
        'municipality_id': fields.many2one("df.municipality", 'Municipality',
                                    domain="[('state_id','=',state_id)]"),
        'state': fields.selection(crm.crm.AVAILABLE_STATES, 'State', size=16, readonly=True,
                                  help='\'New\'the state is taking the lead and opportunity at the time to be created.\
                                  \n\'In process\' Is the state taking an lead to be opened or opportunity to start trading with the contact or client. From this state initiative or opportunity may go to pending state.\
                                  \n\'Closed \' The state takes when it has finished negotiating, successful or not, lead and opportunity.\
                                  \n\'Pending\' The state that takes an initiative or opportunity when there is some disagreement in the negotiation process.\
                                  \n\'Canceled\' The state that takes an initiative or opportunity when one of the parties for any reason, do not wish to continue with the negotiation.')
    }
    
#    def __init__(self, pool, cr):
#        cols = ['partner_id', 'partner_address_id','active', 'date_action_last','date_action','title', 'date_action_next', 'email_from','section_id', 'email_cc', 'description', 'categ_id',
#                'type_id', 'channel_id', 'partner_name', 'optin', 'priority', 'stage_id', 'user_id', 'referred', 'message_ids', 'subjects',
#               'probability','planned_revenue','ref','ref2','phone','date_deadline','title_action','first_name',
#                'last_name','mobile2','phone2','phone3','website','number','street','street3','municipality_id','zip','city','fax', 'mobile','country_id','function']
#        
#        for column in cols:
#            
#            
#            self._columns[column].states.update({'done':[('readonly', True)], 'cancel':[('readonly', True)]})
#            
#        super(df_crm, self).__init__(pool, cr);
    def __init__(self, pool, cr):
        cols = ['partner_id', 'name','partner_address_id','active', 'date_action_last', 'date_action_next', 'email_from','section_id', 'email_cc', 'description', 'categ_id',
                'type_id', 'channel_id', 'partner_name', 'optin', 'priority', 'stage_id', 'user_id', 'referred', 'message_ids', 'subjects',
               'probability','planned_revenue','date_action','ref','ref2','phone','date_deadline','title_action','first_name','last_name',               
#               
#               'function','street','number','street2','street3','city','country_id','zip',
#               'mobile2','phone','phone2','phone3', 'website',
#               'fax','mobile','municipality_id'
               
                ]
        
        for column in cols:
            
            
            self._columns[column].states.update({'done':[('readonly', True)], 'cancel':[('readonly', True)]})
            
        super(df_crm, self).__init__(pool, cr);
    
    
    
    
    def onchange_probability(self, cr, uid, ids, probability, context=None):

        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        if probability > 100:
            raise osv.except_osv(_('Warning !'),_("Grind the probability should be in the range 0-100 %."))

        elif probability < 0:

            raise osv.except_osv(_('Warning !'),_("Grind the probability should be in the range 0-100 %."))

        return {}
    
    def _probability(self, cr, uid, ids):

        for prob in self.browse(cr, uid ,ids):            
        
            if prob.probability > 100:
                return False
            
            elif prob.probability < 0:
                return False
        
        return True
    
    
    def onchange_partner_address_id(self,cr, uid, ids, partner_address_id, context=None):
        
        res_partner_address_object = self.pool.get("res.partner.address")
        partner_address = res_partner_address_object.browse(cr, uid ,partner_address_id)
       
        if not partner_address_id: 
            return {'value':{'title':False, 'function': "", 'street': "",
                    'number': "",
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
        
        
        return {'value':{
            'title': partner_address.title.id,
            'function': partner_address.function,
            'street': partner_address.street,
            'number': partner_address.number,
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
                
        }}
        
        
    
           
    def _convert_opportunity_data(self, cr, uid, lead, customer, section_id=False, context=None):
        crm_stage = self.pool.get('crm.case.stage')
        contact_id = False
        if customer:
            contact_id = self.pool.get('res.partner').address_get(cr, uid, [customer.id])['default']
        if not section_id:
            section_id = lead.section_id and lead.section_id.id or False
        if section_id:
            stage_ids = crm_stage.search(cr, uid, [('sequence','>=',1), ('section_ids','=', section_id)])
        else:
            stage_ids = crm_stage.search(cr, uid, [('sequence','>=',1)])
        stage_id = stage_ids and stage_ids[0] or False
        
        return {
                'planned_revenue': lead.planned_revenue,
                'probability': lead.probability,
                'name': lead.name,
                'partner_id': customer and customer.id or False,
                'user_id': (lead.user_id and lead.user_id.id),
                'type': 'opportunity',
                'stage_id': stage_id or False,
                'date_action': time.strftime('%Y-%m-%d %H:%M:%S'),
                'date_open': time.strftime('%Y-%m-%d %H:%M:%S'),
                'partner_address_id': contact_id,
                'email_from': lead.email_from and to_email(lead.email_from)[0],
                'phone': lead.phone
        }
   
    
    def _get_default_stage(self,cr, uid,context=None):
        
        stage_object = self.pool.get("crm.case.stage")
        stage = stage_object.search(cr, uid, [('name', '=','New')])[0]
        return stage
    
    def onchange_default_partner_id(self, cr, uid, ids, partner_name, partner_id, context=None):

        if not partner_name:
            partner = self.pool.get('res.partner').browse(cr, uid, partner_id, context)
            
            if partner:
                return {'value': {'partner_name': partner.name }}
            else:
                return False
        return False
    
    _constraints = [(_probability,'Grind the probability should be in the range 0-100 %',[])]
    
    _defaults = {
        
        'stage_id':_get_default_stage,
        
        
     }
    
    

    
    def on_change_country(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        location = self.pool.get('res.partner.address')

        return location.on_change_country(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_state(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        location = self.pool.get('res.partner.address')

        return location.on_change_state(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def on_change_municipality(self, cr, uid, ids, country_id, state_id,
                                                municipality_id, context=None):
        location = self.pool.get('res.partner.address')

        return location.on_change_municipality(cr, uid, ids, country_id,
                                    state_id, municipality_id, context=context)

    def onchange_street(self, cr, uid, ids, street, context=None):
        location = self.pool.get('res.partner.address')
        return location.onchange_street(cr, uid, ids, street, context=context)

    def onchange_street2(self, cr, uid, ids, street2, context=None):
        location = self.pool.get('res.partner.address')
        return location.onchange_street2(cr, uid, ids, street2,
                                                              context=context)
    
    def _lead_create_partner_address(self, cr, uid, lead, partner_id, context=None):
        address = self.pool.get('res.partner.address')
        type = 'contact'
        return address.create(cr, uid, {
                    'partner_id': partner_id,
#                    'name': lead.contact_name,
                    'first_name': lead.first_name,
                    'type': type,
                    'last_name': lead.last_name,    
                    'phone': lead.phone,
                    'phone2': lead.phone2,
                    'phone3': lead.phone3,
                    'mobile': lead.mobile,
                    'mobile2': lead.mobile2,
                    'email': lead.email_from and to_email(lead.email_from)[0],
                    'fax': lead.fax,
                    'website': lead.website,
                    'title': lead.title and lead.title.id or False,
                    'function': lead.function,
                    'street': lead.street,
                    'number': lead.number,
                    'street2': lead.street2,
                    'street3': lead.street3,
                    'zip': lead.zip,
                    'city': lead.city,
                    'country_id': lead.country_id and lead.country_id.id or False,
                    'state_id': lead.state_id and lead.state_id.id or False,
                    'municipality_id': lead.municipality_id and lead.municipality_id.id or False,
                })
    
#    
    
    def unlink(self, cr, uid, ids, context=None):
        for lead in self.browse(cr, uid, ids, context):
            if (not lead.section_id.allow_unlink) and (lead.state != 'draft' and lead.state != 'cancel'):
                if lead.type=='lead':
                    raise osv.except_osv(_('Error'),
                        _("You cannot delete lead '%s'; it must be in state 'Draft' to be deleted. " \
                          "You should better cancel it, instead of deleting it.") % lead.name)
                elif lead.type=='opportunity':
                    raise osv.except_osv(_('Error'),
                        _("You cannot delete opportunity '%s'; it must be in state 'Draft' to be deleted. ") % lead.name)
                    
        return super(osv.osv, self).unlink(cr, uid, ids, context)
    
    def case_mark_lost(self, cr, uid, ids, *args):
        """Mark the case as lost: state = done and probability = 0%
        """
        res = super(df_crm, self).case_cancel(cr, uid, ids, *args)
        self.write(cr, uid, ids, {'probability' : 0.0})
        for l in self.browse(cr, uid, ids):
            stage_id = self.stage_find_lost(cr, uid, l.section_id.id or False)
            if stage_id:
                self.stage_set(cr, uid, [l.id], stage_id)
            message = _("The opportunity '%s' has been marked as lost.") % l.name
            self.log(cr, uid, l.id, message)
        return res
    
    def case_open(self, cr, uid, ids, *args):
        """Opens Case"""
        cases = self.browse(cr, uid, ids)
        self.message_append(cr, uid, cases, _('Change of state: Open'))
        for case in cases:
            data = {'state': 'open', 'active': True }
            if not case.user_id:
                data['user_id'] = uid
            self.write(cr, uid, case.id, data)
        self._action(cr, uid, cases, 'open')
        return True
    
    def case_close(self, cr, uid, ids, *args):
        """Closes Case"""
        cases = self.browse(cr, uid, ids)
        cases[0].state # to fill the browse record cache
        self.message_append(cr, uid, cases, _('Change of state: Close'))
        self.write(cr, uid, ids, {'state': 'done',
                                  'date_closed': time.strftime('%Y-%m-%d %H:%M:%S'),
                                  })
        #
        # We use the cache of cases to keep the old case state
        #
        self._action(cr, uid, cases, 'done')
        return True
    
    def case_cancel(self, cr, uid, ids, *args):
        """Cancels Case"""
        cases = self.browse(cr, uid, ids)
        cases[0].state # to fill the browse record cache
        self.message_append(cr, uid, cases, _('Change of state: Cancel'))
        self.write(cr, uid, ids, {'state': 'cancel',
                                  'active': True})
        self._action(cr, uid, cases, 'cancel')
        for case in cases:
            message = _("The case '%s' has been cancelled.") % (case.name,)
            self.log(cr, uid, case.id, message)
        return True
    
    def case_escalate(self, cr, uid, ids, *args):
        """Escalates case to parent level"""
        cases = self.browse(cr, uid, ids)
        for case in cases:
            data = {'active': True}
            if case.section_id.parent_id:
                data['section_id'] = case.section_id.parent_id.id
                if case.section_id.parent_id.change_responsible:
                    if case.section_id.parent_id.user_id:
                        data['user_id'] = case.section_id.parent_id.user_id.id
            else:
                raise osv.except_osv(_('Error !'), _('You can not escalate, you are already at the top level regarding your sales-team category.'))
            self.write(cr, uid, [case.id], data)
        cases = self.browse(cr, uid, ids)
        self.message_append(cr, uid, cases, _('You can escalate, you are already at the top level regarding your sales-team category'))
        self._action(cr, uid, cases, 'escalate')
        return True
    
    def case_pending(self, cr, uid, ids, *args):
        """Marks case as pending"""
        cases = self.browse(cr, uid, ids)
        cases[0].state # to fill the browse record cache
        self.message_append(cr, uid, cases, _('Change of state: Pending'))
        self.write(cr, uid, ids, {'state': 'pending', 'active': True})
        self._action(cr, uid, cases, 'pending')
        return True
    
    def case_reset(self, cr, uid, ids, *args):
        """Resets case as draft"""
        state = 'draft'
        if 'crm.phonecall' in args:
            state = 'open'
        cases = self.browse(cr, uid, ids)
        cases[0].state # to fill the browse record cache
        self.message_append(cr, uid, cases, _('Change of state: Draft'))
        self.write(cr, uid, ids, {'state': state, 'active': True})
        self._action(cr, uid, cases, state)
        return True
    
    

df_crm()

class df_crm_case_section(osv.osv):
    " Sales Team EXTEND"
    _name = "crm.case.section"
    _inherit = "crm.case.section"
    _description = "CRM Case Section Extend"
    
        
    
    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if context == None:
            context = {}
        default_state = context.get('default_state', None)       
        if view_type == 'form':
            return _('Sales Team') if default_state else _('Sales Team')
        elif view_type == 'tree':
            return _('Sales Team') if default_state else _('Sales Teams')            
        return False
    
    def _check_name(self, cr, uid, ids):
        
        if len(ids) > 0:
            
            case = self.browse(cr, uid, ids[0])
            sql = "select c.name from crm_case_section as c where c.id != %d" % ids[0]
            cr.execute(sql)
            names = cr.fetchall()
            str_names = map(lambda data: data[0], names)
            if case.name in str_names:
                return False
        
        return True
    
    _columns = {
        'reply_to': fields.char('Reply-To', size=64, help="The email address put in the 'Reply-To' of all emails sent by Company about cases in this sales team")
        
    }
    
    _constraints = [(_check_name,'The section name must be unique!',[])]
    
df_crm_case_section()

class df_crm_case_categ(osv.osv):
    " CRM CASE EXTEND"
    _name = "crm.case.categ"
    _inherit = "crm.case.categ"
    _description = "CRM Case Category Extend"
#    _sql_constraints = [('section_id', 'unique (section_id)', 'The section must be unique!')]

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

class df_crm_case_channel(osv.osv):
    " CRM CASE EXTEND"
    _name = "crm.case.channel"
    _inherit = "crm.case.channel"
    _description = "CRM Case Channel Extend"
    
    
    _columns = {
        'name': fields.char('Channel Name', size=64, required=True, translate=True)
        
    }
#    _sql_constraints = [('section_id', 'unique (section_id)', 'The section must be unique!')]
    
   
    
df_crm_case_channel()


class df_crm_case_stage(osv.osv):
    """ Stage of case """

    _name = "crm.case.stage"
    _inherit = "crm.case.stage"
    _description = "Stage of case"
    
    
    
       
    def onchange_probability(self, cr, uid, ids, probability, context=None):
#        res = {'value':{}}
        res_users_obj = self.pool.get('res.users')
        user = res_users_obj.browse(cr, uid, uid, context=context)
        
        if not context:
            context = {}
        context.update({'lang':user.context_lang})
        
        if probability > 100:
            raise osv.except_osv(_('Warning !'),_("Grind the probability should be in the range 0-100 %."))
#            probability = 100
        elif probability < 0:
    #            probability = 0
            raise osv.except_osv(_('Warning !'),_("Grind the probability should be in the range 0-100 %."))
        
#        res['value']['probability']=probability
        return {}
    
    
    def unlink(self, cursor, user, ids, context=None):

        stage_id = self.pool.get('crm.lead').search(cursor, user, [('stage_id', 'in', ids)])

        if stage_id:
            raise osv.except_osv(_('Warning !'), _('Unable to remove the stage because it has an lead or opportunity associated.'))

        return super(df_crm_case_stage,self).unlink(cursor, user, ids, context=context)
    
    
        
df_crm_case_stage()

