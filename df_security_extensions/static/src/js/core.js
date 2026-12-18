
openerp.df_security_extensions_core = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;    
   
    openerp.web.Connection.include({    
		
		/**
		 * Executes an RPC call, registering the provided callbacks.
		 *
		 * Registers a default error callback if none is provided, and handles
		 * setting the correct session id and session context in the parameter
		 * objects
		 *
		 * @param {String} url RPC endpoint
		 * @param {Object} params call parameters
		 * @param {Function} success_callback function to execute on RPC call success
		 * @param {Function} error_callback function to execute on RPC call failure
		 * @returns {jQuery.Deferred} jquery-provided ajax deferred
		 */
		rpc: function(url, params, success_callback, error_callback) {
			var self = this;
			// url can be an $.ajax option object
			if (_.isString(url)) {
				url = { url: url };
			}
			// Construct a JSON-RPC2 request, method is currently unused
			params.session_id = this.session_id;
			if (this.debug)
				params.debug = 1;
			var payload = {
				jsonrpc: '2.0',
				method: 'call',
				params: params,
				id: _.uniqueId('r')
			};
			var deferred = $.Deferred();
			this.on_rpc_request();
			var aborter = params.aborter;
			delete params.aborter;
			var request = this.rpc_function(url, payload).then(
				function (response, textStatus, jqXHR) {
					self.on_rpc_response();
					if (!response.error) {
						deferred.resolve(response["result"], textStatus, jqXHR);
					} else if (response.error.data.type === "session_invalid") {
						self.uid = false;
						// TODO deprecate or use a deferred on login.do_ask_login()
						self.on_session_invalid(function() {
							self.rpc(url, payload.params,
								function() { deferred.resolve.apply(deferred, arguments); },
								function() { deferred.reject.apply(deferred, arguments); });
						});
					} else if ( response.error.data.type === "mutiple_session") {
						self.uid = false;
						self.on_session_multiple(function() {
							self.rpc(url, payload.params,
								function() { deferred.resolve.apply(deferred, arguments); },
								function() { deferred.reject.apply(deferred, arguments); });
						});                	
					} else {
						deferred.reject(response.error, $.Event());
					}
				},
				function(jqXHR, textStatus, errorThrown) {
					self.on_rpc_response();
					if (errorThrown != '') {
						var error = {
							code: -32098,
							message: "XmlHttpRequestError " + errorThrown,
							data: {type: "xhr"+textStatus, debug: jqXHR.responseText, objects: [jqXHR, errorThrown] }
						};
						deferred.reject(error, $.Event());
					}
				});
			if (aborter) {
				aborter.abort_last = function () {
					if (!(request.isResolved() || request.isRejected())) {
						deferred.fail(function (error, event) {
							event.preventDefault();
						});
						request.abort();
					}
				};
			}
			// Allow deferred user to disable on_rpc_error in fail
			deferred.fail(function() {
				deferred.fail(function(error, event) {
					if (!event.isDefaultPrevented()) {
						self.on_rpc_error(error, event);
					}
				});
			}).then(success_callback, error_callback).promise();
			return deferred;
		},
		
	    /**
		 * Called when a rpc call fail due to an multiple session attempt.
		 * By default does nothing
		 */
		on_session_multiple: function(retry_callback){}
        //-END-
    });
	openerp.connection = new openerp.web.Connection();
	openerp.web.qweb.default_dict['__debug__'] = openerp.connection.debug;
	//-END-
};
