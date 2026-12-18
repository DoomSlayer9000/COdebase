# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _


def name_selection_groups(ids):
    return 'sel_groups_' + '_'.join(map(str, ids))


def name_boolean_group(id):
    return 'in_group_' + str(id)


class df_account_groups_view(osv.osv):
    """
    Class purpose:
        - Desoft solution to use for the Group View

    Type of inheritances used:
        - Class Inheritance.

    Inheritance Purpose:
        - Used to extend the functionalities of the Group View of OpenERP.

    Inherited model:
        - res.groups

    Model Fields:
        - none

    Restrictions:
        - none

    Related Views:
        - none

    """
    _inherit = 'res.groups'

    def update_user_groups_view(self, cr, uid, context=None):
        '''
        Function update_user_groups_view: The view with id 'base.user_groups_view' inherits the user form view,
                                          and introduces the reified group fields
                                          
        @return: Returns true
                type: boolean
        '''
        view = self.get_user_groups_view(cr, uid, context)
        if view:
            xml = u"""<?xml version="1.0" encoding="utf-8"?>
<!-- GENERATED AUTOMATICALLY BY GROUPS -->
<field name="groups_id" position="replace">
%s
%s
</field>
"""
            xml1, xml2 = [], []
            xml1.append('<separator string="%s" colspan="4"/>' % _('Applications'))
            for app, kind, gs in self.get_groups_by_application(cr, uid,
                                                                context):
                if kind == 'selection':
                    if app and app.name != "Hidden":
                    # application name with a selection field
                        field_name = name_selection_groups(map(int, gs))
                        xml1.append('<field name="%s"/>' % field_name)
                        xml1.append('<newline/>')
                else:
                    # application separator with boolean fields
                    app_name = app and app.name or _('Other')
                    xml2.append('<separator string="%s" colspan="4"/>' % app_name)
                    for g in gs:
                        field_name = name_boolean_group(g.id)
                        xml2.append('<field name="%s"/>' % field_name)
            view.write({'arch': xml % ('\n'.join(xml1), '\n'.join(xml2))})
        return True

df_account_groups_view()

# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
