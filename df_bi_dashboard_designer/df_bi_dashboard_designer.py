##############################################################################
#
# Copyright (c) 2004-2006 TINY SPRL. (http://tiny.be) All Rights Reserved.
#
# WARNING: This program as such is intended to be used by professional
# programmers who take the whole responsability of assessing all potential
# consequences resulting from its eventual inadequacies and bugs
# End users who are looking for a ready-to-use solution with commercial
# garantees and support are strongly adviced to contract a Free Software
# Service Company
#
# This program is Free Software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
#
##############################################################################

from osv import fields,osv
from tools.translate import _
from mako.runtime import _inherit_from
import openerp
import netsvc
from random import randint

DASHBOARD_MENU_STATE = [('saved','Saved'), ('to_open','To open'), ('to_refresh', 'To refresh')]
DASHBOARD_STATE = [('saved','Saved'), ('recent', 'Recent'), ('to_open','To open'), ('to_refresh', 'To refresh')]
LAYOUT_TYPE = [('layout_1',_('Layout 1')), ('layout_1-1', _('Layout 1-1')), ('layout_1-2', 'Layout 1-2'), ('layout_2-1', 'Layout 2-1'), ('layout_2-2', 'Layout 2-2')]
WORDS_TO_TRANSLATE = [(_('Name')), (_('Created:'))]
DASHBOARD_MENU_LIST = [('dashboard_designer_menu','Dashboard designer menu'), ('dashboard_management_menu', 'Dashboard management menu')]


class df_bi_dashboard(osv.osv):
    _name = "df.bi.dashboard"
    _description = "Desoft Business Inteligence Dashboard Designer"    
    _columns = {      
        'name': fields.char(_('Name'), size=256, required=True),
        'description': fields.text(_('Description'), required=False),
        'category': fields.many2one("df.bi.dashboard.category", _("Category"), required=True), 
        'create_date': fields.datetime(_('Creation Date') , readonly=True),
        'write_date': fields.datetime('Write Date' , readonly=True),        
        'layout_type': fields.selection(LAYOUT_TYPE, string="Layout", size=24, invisible=True, required=False, readonly=True),
        'board_1': fields.integer(_('Board 1'), size=24, required=False, invisible=True, readonly=True),
        'board_2': fields.integer(_('Board 2'), size=24, required=False, invisible=True, readonly=True),
        'board_3': fields.integer(_('Board 3'), size=24, required=False, invisible=True, readonly=True),
        'board_4': fields.integer(_('Board 4'), size=24, required=False, invisible=True, readonly=True),
        'menu_ids' : fields.one2many('df.bi.dashboard.menu','dashboard_id', _('Menus')),
        'state' : fields.selection(DASHBOARD_STATE, _('Dashboard state')),       
        'color' : fields.integer(_('Color')),
        'type_w_1': fields.char('Widget 1', size=24, required=False, invisible=True, readonly=True),
        'type_w_2': fields.char('Widget 2', size=24, required=False, invisible=True, readonly=True),
        'type_w_3': fields.char('Widget 3', size=24, required=False, invisible=True, readonly=True),
        'type_w_4': fields.char('Widget 4', size=24, required=False, invisible=True, readonly=True),
        'filter_ids': fields.one2many('df.bi.dashboard.filters', 'dashboard_id', _('Filters')),
        #'filter_ids': fields.many2many('df.bi.dashboard.filters', 'df_bi_dashboard_filter_rel', 'dashboard_id', 'filter_id', 'Filters'),
     }

    _default = { 'state' : 'new'}

    _active_menu_id = None

#################################   Menu section  #################################
    def get_menus_ids(self, cr, uid):
        """
        This function get the of each menu for go to them.
        :param cr: database cursor.
        :param uid: current user id.
        :return: ids from menu associated to the module.
        """
        context = None
        models_data = self.pool.get('ir.model.data')
        ids_menu = models_data.search(cr, uid, [('name','=','df_bi_dashboard_designer')],context)[0]
        menu_dashboard_designer = models_data.browse(cr, uid, ids_menu, context).res_id
        ids_menu = models_data.search(cr, uid, [('name','=','df_bi_dashboard_management')],context)[0]
        menu_dashboard_management = models_data.browse(cr, uid, ids_menu, context).res_id
        ids_menu = models_data.search(cr, uid, [('name','=','view_df_bi_dashboard_form')],context)[0]
        view_df_bi_dashboard_form = models_data.browse(cr, uid, ids_menu, context).res_id
        return {
            'dashboard_designer_menu': menu_dashboard_designer,
            'dashboard_management_menu': menu_dashboard_management,
            'dashboard_designer_save_form': view_df_bi_dashboard_form
        }

    def show_menu(self, cr, uid, ids, context= None):
        """
        Execute an action that show a list of menu.
        associated to dashboard specified in ids.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: action to show menu list.
        """
        dashboard_menu = self.pool.get('df.bi.dashboard.menu')
        dashboard_menu_ids = dashboard_menu.search(cr,uid, [('dashboard_id','=', ids[0])])
        if len(dashboard_menu_ids) > 0:       
            return {
                'name' : 'Dashboard Menu List',
                'view_type' : 'form',
                'view_mode' : 'tree',
                'res_model' : 'df.bi.dashboard.menu',
                'type': 'ir.actions.act_window',
                'domain': [('dashboard_id', '=', ids[0])],
                'target' : 'new',
                'flags' : {
                        'search_view': True,
                        'sidebar' : True,
                        'views_switcher' : False,
                        'action_buttons' : True,
                        'pager': True
                    }
            }
    
    def has_menu(self, cr, uid, ids, context = None):      
        """
        Return if specified dashboard (by ids) has menu or not.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: True or False.
        """
        opened_dashboard = self.pool.get('df.bi.dashboard.menu')
        opened_dashboard_ids = opened_dashboard.search(cr,uid,[('dashboard_id', '=', ids)])
        return len(opened_dashboard_ids) > 0

    #################################   ORM inherit  #################################
    def create(self, cr, uid, vals, context=None):
        """
        Insert dashboard in database.
            1-Change (state = 'recent') to load dashboard data after create.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param vals: values to update or create this element params to create a dashboard.
        :param context: additional data from the view.
        :return: orm function create.
        """
        vals['color'] = randint(1,10)
        vals['state'] = 'recent'
        return super(df_bi_dashboard, self).create(cr, uid, vals, context=context)

    def unlink(self, cr, uid, ids, context=None):
        """
        Remove dashboard and menu(s) associated from database.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: orm function (unlink).
        """
        menus = self.pool.get('df.bi.dashboard.menu')
        for id in ids:
            menu_ids = menus.search(cr,uid,[('dashboard_id','=',id)])
            menus.unlink(cr, uid, menu_ids)
        return super(df_bi_dashboard, self).unlink(cr, uid, ids, context=context)

    def read(self, cr, uid, ids, fields=None, context=None, load='_classic_read'):
        return super(df_bi_dashboard, self).read(cr, uid, ids,fields, context, load)

    #################################   Open Dashboard   #################################
    def refresh_page(self, cr, uid,):
        """
        return if refresh js page.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :return: True or False.
        """
        dashboard_ids = self.search(cr,uid,[('state','=','to_refresh')])
        if len(dashboard_ids) > 0:
            self.write(cr,uid,dashboard_ids, {'state':'saved'})
            return True
        return False

    def open_update(self, cr, uid, ids, context=None):
        """
        Call (edit_update) for js.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: function (edit_update).
        """
        self.write(cr, uid, ids[0], {'state': 'to_open'})
        return {'type': 'ir.actions.act_window_close'}

    def edit_update(self, cr, uid, ids, context=None):
        """
        Function to open or edit dashboard from menu (state = 'to_open'):
            1-Go to dashboard designer to open (xml).
            2-Open dashboard in dashboard designer (js).
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: 1-action "Client" (for xml).
                 2-action "Close" (for js).
        """
        self.write(cr, uid, ids[0], {'state': 'to_open'})
        self._active_menu_id = self.get_menus_ids(cr, uid)['dashboard_designer_menu']
        return {
            'type': 'ir.actions.client',
            'tag': 'df.bi.dashboard_interface.ui',
            'res_model' : 'df.bi.dashboard',
            'name' : 'Edit dashboard'
        }

    def open_saved(self, cr, uid, ids):
        """
        Get id from dashboard that has (state = 'to_open').
        and return its metadata or False.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :return: 1-function (get_dashboard_data).
                 2-False (no dashboard to open).
        """
        opened_dashboard_ids = self.search(cr,uid,[('state','=','to_open')])
        if len(opened_dashboard_ids) > 0:
            self.write(cr, uid, opened_dashboard_ids, {'state': 'saved'})
            return self.get_dashboard_data(cr, uid, opened_dashboard_ids[0])
        return False

    def exist_dashboard(self, cr, uid, ids = []): 
        """
        Return if exist given dashboard (ids) in database:
            1-ids = []: exist almost one.
            2-ids not []: exist dashboards specified by ids.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :return: True or False.
        """
        return len(self.search(cr,uid,ids)) > 0

    #################################   Save Dashboard   #################################
    def set_boards(self, cr, uid, context):
        """
        Return type of boards as Dictionary for "Kanban View"
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param context: additional data from the view.
        :return: Dictionary with type of boards
        """
        if context.has_key('layout_type'):
            context['type_w_1'] = "<null>"
            context['type_w_2'] = "<null>"
            context['type_w_3'] = "<null>"
            context['type_w_4'] = "<null>"
            if context['board_1'] <> 0:
                context['type_w_1'] = self.pool.get('df.bi.widget').browse(cr, uid, context['board_1']).type
            if context['board_2'] <> 0:
                context['type_w_2'] = self.pool.get('df.bi.widget').browse(cr, uid, context['board_2']).type
            if context['board_3'] <> 0:
                context['type_w_3'] = self.pool.get('df.bi.widget').browse(cr, uid, context['board_3']).type
            if context['board_4'] <> 0:
                context['type_w_4'] = self.pool.get('df.bi.widget').browse(cr, uid, context['board_4']).type
        return context

    def save(self, cr, uid, ids, context):
        """
        Write in database given dashboard data specified in (context):
            1-Change (state = 'recent') to load dashboard data after save.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: 1-action "Close" (for js).
                 2-function (get_dashboard_data) (for js).
        """
        if context.has_key('dashboard_data'):
            context['dashboard_data'] = self.set_boards(cr, uid, context['dashboard_data'])
            vals = context['dashboard_data']
            vals['name'] = context['name']
            vals['category'] = context['category']
            vals['description'] = context['description']
            vals['state'] = 'recent'
            self.save_filters(cr, uid, ids[0], context)
            self.write(cr, uid, ids, vals, '')
            return {'type': 'ir.actions.act_window_close'}
        else:
            if context.has_key('filters'):
                self.save_filters(cr, uid, ids, context)
            context = self.set_boards(cr, uid, context)
            self.write(cr, uid, ids, context, '')
            return self.get_dashboard_data(cr,uid,ids)

    #################################   Load Dashboard   #################################
    def load_data_after_save(self, cr, uid):
        """
        Load data to update js data after save an UnSaved dashboard.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :return: 1-function (get_dashboard_data).
                 2-False.
        """
        opened_dashboard_ids = self.search(cr,uid,[('state','=','recent')])
        if len(opened_dashboard_ids) > 0:
            id = self.browse(cr, uid, opened_dashboard_ids)[0].id
            self.write(cr, uid, id, {'state' : 'saved'},'')
            return self.get_dashboard_data(cr, uid, id)
        return False

    def save_filters(self, cr, uid, ids, context):
        """
        Remove filters of selected dashboard and add to it
        the specific filters for this.
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        """
        filters = []
        if context.has_key('filters'):
            filters =  context['filters']
        elif context['dashboard_data'].has_key('filters'):
            filters = context['dashboard_data']['filters']

        all_filters = self.pool.get('df.bi.dashboard.filters')
        filters_ids = all_filters.search(cr, uid, [('dashboard_id', '=', ids)])
        all_filters.unlink(cr, uid, filters_ids)
        for filter in filters:
            filter['dashboard_id'] = ids
            all_filters.create(cr, uid, filter)

    def get_filters(self, cr, uid, id):
        """
        Get all dashboard filters as dictionary
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param id: given dashboard id to get it.
        :return: Dictionary with filters data
        """
        all_filters = self.pool.get('df.bi.dashboard.filters')
        filters_ids = all_filters.search(cr, uid, [('dashboard_id', '=', id)]);
        dashboards_filters = all_filters.browse(cr, uid, filters_ids)
        filters = []
        for filter in dashboards_filters:
            filt = {
                'name' : filter.name,
                'numerical_id': filter.numerical_id,
                'cube_name' : filter.cube_name,
                'schema_name' : filter.schema_name,
                'boards' : filter.boards
            }
            filters.append(filt)
        return filters

    def get_dashboard_data(self, cr, uid, id):
        """
        Get dashboard data from given dashboard (id).
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param id: given dashboard id to get it.
        :return: dashboard data (for js).
        """
        dashboard = self.browse(cr, uid, id)
        if dashboard:
            return {
                'id' : dashboard.id,
                'name' : dashboard.name,
                'category' : dashboard.category.id,
                'layout_type' : dashboard.layout_type,
                'board_1' : dashboard.board_1,
                'board_2' : dashboard.board_2,
                'board_3' : dashboard.board_3,
                'board_4' : dashboard.board_4,
                'state' : dashboard.state,
                'filters': self.get_filters(cr, uid, id)
            }
        return False

    def delete_dashboard(self, cr, uid, id):
        """
        Remove from database given Dashboard by (id)
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param id: given dashboard id to get it.
        """
        self.unlink(cr, uid, [id])
df_bi_dashboard();

class df_bi_dashboard_category(osv.osv):
    _name = "df.bi.dashboard.category"    
    _description = "Categories to classify dashboards"
    _columns = {                
        'name': fields.char(_('Name'), size=24, required=True),
        'description': fields.text(_('Description'), size=200, required=False),
     }
    _sql_constraints = [('name_unique','unique (name)', 'This name already exist.'),]
df_bi_dashboard_category()

class df_bi_dashboard_filters(osv.osv):
    _name = "df.bi.dashboard.filters"
    _description = "Filters to apply dashboards"
    _columns = {
        'name': fields.char(_('Name'), size=24, required=True),
        'numerical_id': fields.char('Numerical id', size=24, required=True),
        'schema_name': fields.char('Schema name', size=24, required=True),
        'cube_name': fields.char('Cube name', size=24, required=True),
        'dashboard_id': fields.many2one('df.bi.dashboard', 'Dashboards', ondelete='cascade'),
        'boards': fields.char('Boards', size=24),
    }

    def get_filters(self, cr, uid, ids, context = None):
        """
        Get Filter for given Dashboard By (ids)
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: Dictionary
        """
        filters_ids = self.search(cr, uid, [('dashboard_id', '=', ids)])
        return self.browse(cr, uid, filters_ids)

    def get_filters_name(self, cr, uid, ids, context = None):
        """
        Return the names of filters for given dashboard (ids)
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: List
        """
        filters = self.get_filters(cr, uid, ids, context)
        filter_names = []
        for filter in filters:
            filter_names.append(filter)
        return filter_names
df_bi_dashboard_category()

class df_bi_dashboard_menu(osv.osv):
    _name = "df.bi.dashboard.menu"
    _description = "Menu Create for DashBoard"
    _columns = {
         'name': fields.char(_('Name'), size=64, required=True),         
         'dashboard_id': fields.many2one('df.bi.dashboard', string=_('Dashboard'), required=False),
         'menu_parent_id': fields.many2one('ir.ui.menu', _('Parent Menu'), requiered = False, select=True, ondelete='cascade'),
         'menu_id': fields.many2one('ir.ui.menu', _('Menu'), required=False, ondelete='cascade'),
         'action_menu_id':fields.many2one('ir.actions.client', _('Action'), required=False, ondelete='cascade'),
         'create_date': fields.datetime(_('Creation Date') , readonly=True),
         'state' : fields.selection(DASHBOARD_MENU_STATE, 'Dashboard menu state'),
        }
    #################################   ORM inherit  #################################
    def create(self, cr, uid, vals, context):
        """
        Insert menu in database:
            1-Change (state = 'saved') as default
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param vals: values to update or create this element.
        :param context: additional data from the view.
        :return: orm function create.
        :raise: Creation error. Menu no has menu parent.
        """
        if vals['menu_parent_id'] == False:
            raise osv.except_osv(_('Creation error !'), _('Please select parent menu !'))
        vals['state'] = 'saved'
        return super(df_bi_dashboard_menu, self).create(cr, uid, vals, context)

    def unlink(self, cr, uid, ids, context=None):
        """
        Remove menu and actions from database:
            1-Change dashboard (state = 'to_refresh') for refresh (js).
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: orm function (unlink).
        """
        if len(ids) > 0:
            dashboard_id = self.browse(cr, uid, ids[0]).dashboard_id.id
            dashboard = self.pool.get('df.bi.dashboard').write(cr, uid, dashboard_id, {'state' : 'to_refresh'})
            menus = self.browse(cr, uid, ids)
            for menu in menus:
                self.pool.get('ir.ui.menu').unlink(cr, uid, menu.menu_id.id)
                self.pool.get('ir.actions.client').unlink(cr, uid, menu.action_menu_id.id)
            return super(df_bi_dashboard_menu, self).unlink(cr, uid, ids, context=context)

    def open(self, cr, uid, menu_id = None):
        """
        Get dashboard data associated to this (menu_id) (for js).
        or menu_id that has (state = 'to_open').
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param menu_id: current menu id to get the associated dashboard data.
        :return: 1-menu_id.
                 2-function (get_dashboard_data) (for js).
        """
        open_id = self.search(cr,uid,[('state','=','to_open')])
        if len(open_id) > 0:
            self.write(cr, uid, open_id, {'state':'saved'})
            menu_id = self.browse(cr, uid, open_id[0]).menu_id.id
        return self.get_dashboard_data(cr, uid, menu_id)
    
    def get_dashboard_data(self, cr, uid, menu_id):
        """
        Get dashboard data from specified menu id (menu_id).
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param menu_id: menu id associated to dashboard.
        :return: dashboard data (for js).
        :raise: This menu was deleted from database.
        """
        self_menu_ids = self.search(cr, uid, [('menu_id', '=', menu_id)], None)
        if len(self_menu_ids) == 0:
            return
            #raise osv.except_osv(_('Menu not found!'), _('Menu not found'))
        id = self_menu_ids[0]
        dashboard = self.browse(cr, uid, id).dashboard_id;
        return {
            'id' : dashboard.id,
            'name' : dashboard.name,
            'category' : dashboard.category.name,
            'layout' : dashboard.layout_type,
            'board_1' : dashboard.board_1,
            'board_2' : dashboard.board_2,
            'board_3' : dashboard.board_3,
            'board_4' : dashboard.board_4,
            'filters' : self.get_filters(cr, uid, dashboard.id)
        }

    def remove_menu(self, cr, uid, menu_id):
        all_menus = self.pool.get('ir.ui.menu')
        return all_menus.unlink(cr, uid, menu_id)


    def get_filters(self, cr, uid, id):
        """
        Return a list with 'Name' and 'Numerical_id'
        for each filter from given dashboard (id)
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param id: given dashboard id to get it.
        :return: List
        """
        all_filters = self.pool.get('df.bi.dashboard.filters')
        filters_ids = all_filters.search(cr, uid, [('dashboard_id', '=', id)]);
        dashboards_filters = all_filters.browse(cr, uid, filters_ids)
        filters = []
        for filter in dashboards_filters:
            filt = {
                'name' : filter.name,
                'numerical_id': filter.numerical_id
            }
            filters.append(filt)
        return filters

    def dashboard_menu_create(self, cr, uid, ids, context):
        """
        Create menu(ir.ui.menu), action (ir.actions.client) and
        associate its to current dashboard, specified in context:
            1-Change dashboard state for js refresh (state = "to_refresh").
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: 1-orm function (write).
                 2-action (close) (for js).
        """

        if context['task'] <> 'cancel':
            id = ids[0]
            dashboard_id = context['dashboard_id']
            self_data = self.browse(cr, uid, id, dashboard_id)
            action_ui = self.pool.get('ir.actions.client')
            menu_table = self.pool.get('ir.ui.menu')
            group = self.pool.get('res.groups')
            group_ids = group.search(cr,uid,[("name","=","Business Intelligence Consultant"),("name","=","Business Intelligence Manager")])

            action_id = action_ui.create(cr, uid, {
                'name': self_data.name,
                'tag': 'df.bi.dashboard_viewer.ui',
                }, context=context)

            menu_id = menu_table.create(cr, uid, {
                'name': self_data.name,
                'parent_id': self_data.menu_parent_id.id,
                'icon': 'STOCK_SELECT_COLOR',
                'action': 'ir.actions.client,' + str(action_id),
                'groups_id' : [(6,0,group_ids)]
            }, context=context)
            self.pool.get('df.bi.dashboard').write(cr, uid, dashboard_id, {'state' : 'to_refresh'})
            super(df_bi_dashboard_menu, self).write(cr, uid, id, {
                'action_menu_id':action_id, 'menu_id': menu_id, 'dashboard_id': dashboard_id }, context)
        return {'type': 'ir.actions.act_window_close'}

    def go_to(self, cr, uid, ids, context = None):
        """
        Go to menu or get menu id to js.
            1-Change dashboard state (state = "to_open").
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: 1-action (client) (for xml).
                 2-menu id (for js) (Note: js will open the menu).
        """
        super(df_bi_dashboard_menu, self).write(cr, uid, ids[0], {'state':'to_open'}, context)
        if context and context['xml']:
            return {
                    'type': 'ir.actions.client',
                    'tag': 'df.bi.dashboard_viewer.ui',
                    'res_model' : 'df.bi.dashboard',
                }
        menu_id = self.browse(cr, uid, ids[0], context).menu_id.id
        return {'menu_id': menu_id}

    def get_menu_to_open(self, cr, uid, ids = None, context=None):
        """
        Get menu id to open (js).
        :param cr: current row database pointer.
        :param uid: user logged id.
        :param ids: ids that referenced in the view.
        :param context: additional data from the view.
        :return: False or menu id.
        """

        if context and context.has_key('menu_type'):
            return False
        id_to_open = self.search(cr,uid, [('state','=','to_open')])
        if len(id_to_open) == 0:
            return False
        super(df_bi_dashboard_menu, self).write(cr, uid, id_to_open, {'state':'saved'}, context)
        return self.browse(cr,uid, id_to_open[0], context).menu_id.id
df_bi_dashboard_menu()