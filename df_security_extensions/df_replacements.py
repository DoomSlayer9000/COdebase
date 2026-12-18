# -*-coding:utf-8-*-
'''
Created on Jun 26, 2013

@author: Shaka
'''
from . import df_user_util
from openerp.addons.web.common import nonliterals, openerplib, http, release
from openerp.service.web_services import _initialize_db
from df_user_util import *
from  df_base_tools.wraptools import replaces
import logging
import openerp
import pprint
import simplejson
import sys
import traceback
import werkzeug.wrappers
import xmlrpclib
from openerp.osv.orm import BaseModel
from df_orm import CorruptedDataException
 

_logger = logging.getLogger(__name__)

nonliterals._ALLOWED_KEYS = nonliterals._ALLOWED_KEYS.union(frozenset([BaseModel.CONCURRENCY_CHECK_FIELD]))

class MultipleAuthenticationError(Exception):
    """
    An error thrown when a multiple authentication attempt to an OpenERP server is performed .
    """
    pass

@replaces(openerp.addons.web.common.http.JsonRequest.dispatch) # @UndefinedVariable
def http_json_request_dispatch(self, controller, method):
    """ Calls the method asked for by the JSON-RPC2 or JSONP request

    :param controller: the instance of the controller which received the request
    :param method: the method which received the request

    :returns: an utf8 encoded JSON-RPC2 or JSONP reply
    """
    args = self.httprequest.args
    jsonp = args.get('jsonp')
    requestf = None
    request = None
    request_id = args.get('id')

    if jsonp and self.httprequest.method == 'POST':
        # jsonp 2 steps step1 POST: save call
        self.init(args)
        self.session.jsonp_requests[request_id] = self.httprequest.form['r']
        headers=[('Content-Type', 'text/plain; charset=utf-8')]
        r = werkzeug.wrappers.Response(request_id, headers=headers)
        return r
    elif jsonp and args.get('r'):
        # jsonp method GET
        request = args.get('r')
    elif jsonp and request_id:
        # jsonp 2 steps step2 GET: run and return result
        self.init(args)
        request = self.session.jsonp_requests.pop(request_id, "")
    else:
        # regular jsonrpc2
        requestf = self.httprequest.stream

    response = {"jsonrpc": "2.0" }
    error = None
    try:
        # Read POST content or POST Form Data named "request"
        if requestf:
            self.jsonrequest = simplejson.load(requestf, object_hook=nonliterals.non_literal_decoder)
        else:
            self.jsonrequest = simplejson.loads(request, object_hook=nonliterals.non_literal_decoder)
        self.init(self.jsonrequest.get("params", {}))
        if _logger.isEnabledFor(logging.DEBUG):
            _logger.debug("--> %s.%s\n%s", controller.__class__.__name__, method.__name__, pprint.pformat(self.jsonrequest))
        response['id'] = self.jsonrequest.get('id')
        response["result"] = method(controller, self, **self.params)
    except MultipleAuthenticationError:
        error = {
            'code': 100,
            'message': "OpenERP Session Invalid",
            'data': {
                'type': 'mutiple_session',
                'debug': traceback.format_exc()
            }
        }

    except openerplib.AuthenticationError:
        error = {
            'code': 100,
            'message': "OpenERP Session Invalid",
            'data': {
                'type': 'session_invalid',
                'debug': traceback.format_exc()
            }
        }
    except CorruptedDataException, e:
        err_msg = e.message[1:]
        fcode = 'warning -- Operation Canceled\n\n%s' % (err_msg,)
        '''warning -- Please use a strong  password letter digits and symbols.'''
        error = {'code': 200,
                 'message': 'OpenERP Server Error',
                 'data': {
                    'type': 'server_exception',
                    'fault_code': fcode,
                    'debug': "Client %s\nServer %s" % (
                    "".join(traceback.format_exception("", None, sys.exc_traceback)), err_msg)
                }
            }
    except xmlrpclib.Fault, e:
        if e.faultCode.startswith('$'):
            err_msg = e.message[1:]
            fcode = 'warning -- Operation Canceled\n\n%s' % (err_msg,)
            '''warning -- Please use a strong  password letter digits and symbols.'''
            error = {'code': 200,
                    'message': 'OpenERP Server Error',
                    'data': {
                       'type': 'server_exception',
                       'fault_code': fcode,
                       'debug': "Client %s\nServer %s" % (
                       "".join(traceback.format_exception("", None, sys.exc_traceback)), err_msg)
                   }
               }
        else:
            error = {
                'code': 200,
                'message': "OpenERP Server Error",
                'data': {
                    'type': 'server_exception',
                    'fault_code': e.faultCode,
                    'debug': "Client %s\nServer %s" % (
                    "".join(traceback.format_exception("", None, sys.exc_traceback)), e.faultString) # @UndefinedVariable
                }
            }
    except Exception, ex:
        logging.getLogger(__name__ + '.JSONRequest.dispatch').exception\
            ("An error occured while handling a json request")
        error = {
            'code': 300,
            'message': "OpenERP WebClient Error",
            'data': {
                'type': 'client_exception',
                'debug': "Client %s" % traceback.format_exc()
            }
        }
    if error:
        response["error"] = error

    if _logger.isEnabledFor(logging.DEBUG):
        _logger.debug("<--\n%s", pprint.pformat(response))

    if jsonp:
        mime = 'application/javascript'
        body = "%s(%s);" % (jsonp, simplejson.dumps(response, cls=nonliterals.NonLiteralEncoder),)
    else:
        mime = 'application/json'
        body = simplejson.dumps(response, cls=nonliterals.NonLiteralEncoder)
    
    r = werkzeug.wrappers.Response(body, headers=[('Content-Type', mime), ('Content-Length', len(body))])
    return r

@replaces(openerp.addons.web.common.session.OpenERPSession.authenticate) # @UndefinedVariable
def session_openerp_session_authenticate(self, db, login, password, env):
    uid = self.proxy('common').authenticate(db, login, password, env)
    self.bind(db, uid, login, password)
    if df_user_util._is_loged_in(db, uid):
        raise MultipleAuthenticationError('There is another active session for this user!!!')
    if uid: self.get_context()
    return uid

@replaces(openerp.addons.web.controllers.main.Session.get_session_info)  # @UndefinedVariable
@http.jsonrequest
def main_session_get_session_info(self, req):
    result = self.session_info(req)
    if df_user_util._is_loged_in(req.session._db, req.session._uid) and df_user_util._is_loged_in_on_different_session(req.session._db, req.session._uid, req.session_id):
        req.session._uid = None
        result['uid'] = None
    else:
        df_user_util._set_session(req.session._db, req, req.session._uid)
    return result

@replaces(openerp.addons.web.controllers.main.Session.authenticate)  # @UndefinedVariable
@http.jsonrequest
def main_session_authenticate(self, req, db, login, password, base_location=None):
    wsgienv = req.httprequest.environ
    xrelease = release
    env = dict(
        base_location=base_location,
        HTTP_HOST=wsgienv['HTTP_HOST'],
        REMOTE_ADDR=wsgienv['REMOTE_ADDR'],
        user_agent="%s / %s" % (xrelease.name, xrelease.version),
    )
    uid = req.session.authenticate(db, login, password, env)
    df_user_util._set_session(db, req, uid)
    return self.session_info(req)

@replaces(openerp.addons.web.controllers.main.Session.destroy)  # @UndefinedVariable
@http.jsonrequest
def main_session_destroy(self, req):
    req.session._suicide = True
    df_user_util._clear_session(req.session._db, req.session._uid)

@replaces(openerp.service.security.check)
def check(db, uid, passwd):
    pool = pooler.get_pool(db)
    user_obj = pool.get('res.users')
    return not user_obj or (user_obj and user_obj.check(db, uid, passwd))

@replaces(openerp.service.web_services.db.dispatch)
def dispatch(self, method, params):
    if method in [ 'create', 'get_progress', 'drop', 'dump',
        'restore', 'rename',
        'change_admin_password', 'migrate_databases',
        'create_database' ]:
        passwd = params[0]
        params = params[1:]
        openerp.service.security.check_super(passwd)
    elif method in [ 'db_exist', 'list', 'list_lang', 'server_version' ]:
        # params = params
        # No security check for these methods
        pass
    else:
        raise KeyError("Method not found: %s" % method)
    if method == 'create':
        '''forcing blocking database creation'''
        fn = getattr(self, 'exp_'+method+"_database")
    else:
        fn = getattr(self, 'exp_'+method)
    return fn(*params)

@replaces(openerp.service.web_services.db.exp_create_database)
def exp_create_database(self, db_name, demo, lang, user_password='admin'):
    """ Similar to exp_create but blocking."""
    self.id_protect.acquire()
    self.id += 1
    id = self.id
    self.id_protect.release()

    self.actions[id] = {'clean': False}

    _logger.info('CREATE DATABASE %s', db_name.lower())
    self._create_empty_database(db_name)
    _initialize_db(self, id, db_name, demo, lang, user_password)
    return id

@replaces(openerp.service.web_services.db.exp_get_progress)
def exp_get_progress(self, id):
    action_id_thread = self.actions[id].get('thread', None)
    if action_id_thread and action_id_thread.isAlive():
        return (min(self.actions[id].get('progress', 0),0.95), [])
    else:
        clean = self.actions[id]['clean']
        if clean:
            users = self.actions[id]['users']
            self.actions.pop(id)
            return (1.0, users)
        else:
            e = self.actions[id]['exception'] # TODO this seems wrong: actions[id]['traceback'] is set, but not 'exception'.
            self.actions.pop(id)
            raise Exception, e
