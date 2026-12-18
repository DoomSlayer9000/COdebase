# -*- coding: utf-8 -*-
""" Created on Jul 11, 2013
@bug: 5414 Calendar View translation loading reported from df_crm module

@author: peterjunior
"""

from openerp.addons.web.controllers.main import WebClient
import openerp.addons.web.common.http as openerpweb
import glob
import os


class WebClientCalendar(WebClient):
    """ Web controller for fix web_calendar's schedule loading translation language;
    
    Translation for the web_calendar module are in the static/lib/dhtmlxScheduler/sources_XX.js 
    and static/lib/dhtmlxScheduler/sources_recurring_XX.js, but not all language have translation.
    This translation language must be loaded during the initialization process after a user has
    authenticated; that is the moment in what the web module (WebClient controller) request for the 
    js files to load, unfortunately the __openerp__ manifes file cant be use for that because until
    the user is authenticated we dont know the user's configured language.
    
    Perhaps this issue cant be carriage out in javascript modifying the openerp.web_calendar.CalendarView
    with a include call to it and redefining the init or start method, but i think that this methods only
    are fired after of loading the module and when an action is triggered; an example of this may be
    openerp.web_calendar.CalendarView.include({
        init: function(....) {
            var self = this;
            this.rpc('/web/webcalendar/translations', {mods: 'web_calendar'}).pipe(function(files) {
                self.session.connection.do_load_js(files);
            });
            this._super(...);
        }
    });
    we have to check  how many times this methods is invoked to avoid the load of that files many tines.
    
    The module was intensionaly named web_calendar_fix, primary to forse load after web module, and
    second to avoid unnecessary redefinition of web methods. Must be carefully to extend this controller
    in case of necessity, and ensure to call the manifest_glob method redefined here.
    
    The static folder is merely for inform to openerp that his module is a web module and the 
    web_calendar_fixer.js file is to let git take into account that folder  
    """
#    _cp_path = "/web/webclient"

#    @openerpweb.jsonrequest
#    def jslist(self, req, mods=None):
#        return self.manifest_list(req, mods, 'js')

#    @openerpweb.httprequest
#    def js(self, req, mods=None):
#        return super(WebClientCalendar, self).js(req, mods)

    def manifest_glob(self, req, addons, key):
        """ try to load web_calendar scheduler translation files """

        res = super(WebClientCalendar, self).manifest_glob(req, addons, key)
        # process only when needed
        if key in ['js', ]:
            # try to capture a valid session info for language translation
            rqs = [s for i, s in req.httprequest.session.iteritems() if s._uid] or []
            # if we have context then can try to do something
            if rqs and rqs[0].context:
                # try to get the language from the context
                lang = rqs[0].context.get('lang')
                if lang:
                    lang = lang.split('_')[0].strip()
                if not lang:
                    return res
                # check of addons
                if addons is None:
                    addons = self.server_wide_modules(req)
                else:
                    addons = addons.split(',')
                r = []
                for addon in filter(lambda x: x == 'web_calendar', addons):
                    manifest = openerpweb.addons_manifest.get(addon, None)
                    if not manifest:
                        continue
                    # ensure does not ends with /
                    addons_path = os.path.join(manifest['addons_path'], '')[:-1]
                    manifest_path = {
                        'js': [
                            'static/lib/dhtmlxScheduler/sources/locale_%s.js',
                            'static/lib/dhtmlxScheduler/sources/locale_recurring_%s.js',
                            ],
                        'css': [],
                        }
                    globlist = map(lambda x: x % lang, manifest_path[key])
                    for pattern in globlist:
                        for path in glob.glob(os.path.normpath(os.path.join(addons_path, addon, pattern))):
                            r.append( (path, path[len(addons_path):]))
                res.extend(r)
        return res

