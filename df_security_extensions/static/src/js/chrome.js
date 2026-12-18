
openerp.df_security_extensions_chrome = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
	
    openerp.web.Login.include({
		/**
		 * Performs actual login operation, and UI-related stuff
		 *
		 * @param {String} db database to log in
		 * @param {String} login user login
		 * @param {String} password user password
		 */
		do_login: function (db, login, password) {
			var self = this;
			this.$element.removeClass('login_invalid');
			this.$element.removeClass('login_multiple');
			this.session.on_session_invalid.add({
				callback: function () {
					self.$element.addClass("login_invalid");
				},
				unique: true
			});
			this.session.on_session_multiple.add({
				callback: function () {
					self.$element.addClass("login_multiple");
				},
				unique: true
			});
			this.session.session_authenticate(db, login, password).then(function() {
				self.$element.removeClass("login_invalid");
				self.$element.removeClass('login_multiple');
				if (self.has_local_storage) {
					if(self.remember_credentials) {
						localStorage.setItem('last_db_login_success', db);
						localStorage.setItem('last_login_login_success', login);
						if (jQuery.deparam(jQuery.param.querystring()).debug != undefined) {
							localStorage.setItem('last_password_login_success', password);
						}
					} else {
						localStorage.setItem('last_db_login_success', '');
						localStorage.setItem('last_login_login_success', '');
						localStorage.setItem('last_password_login_success', '');
					}
				}
			});
		}
		//-END-
	});
	//-END-
};
