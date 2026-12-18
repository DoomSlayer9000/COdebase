
openerp.df_base_web_views = function (openerp) {

    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    var str_to_boolean = openerp.df_base_web.utils.str_to_boolean;
    var VF = openerp.df_base_web.utils.VF;

    openerp.web.FormView.include({
        init: function() {
            this._super.apply(this,arguments);
            //this.options.duplicate = false;
        },
        do_onchange: function() {
            this._super.apply(this, arguments);
            if(this.options && this.options.modifiers){
                var need_refresh = false;
                for (var a in this.options.modifiers) {
                    var opt = openerp.web.form.compute_domain(this.options.modifiers[a], this.fields);
                    if(this.options[a] != undefined){
                        if(this.options[a] != opt){
                            need_refresh = true;
                            this.options[a] = opt;
                        }
                    } else{
                        need_refresh = true;
                        this.options[a] = opt;
                    }
                }
                var values = this.get_fields_values();
                var self = this;
                if(need_refresh && this.need_refresh != undefined && this.has_been_loaded){
                    $.when(this.init_view()).then(function() {
                        for (var f in values) {
                            var field = self.fields[f];
                            // If field is not defined in the view, just ignore it
                            if (field) {
                                var value = values[f];
                                if (field.get_value() != value) {
                                    field.set_value(value);
                                    field.dirty = true;
                                }
                            }
                        }
                    });
                }
                this.need_refresh = false;
            }
        },
        on_loaded: function(data, grouped) {
            if(data.arch.attrs.options){
                var opt = JSON.parse(data.arch.attrs.options);
                this.options = _.extend(this.options, opt);
            }
            if(this.options.action && this.options.action.context){
                this.options = _.extend(this.options, this.options.action.context);
            }

            //-Noel- Oculatando botones "Create,Delete,Edit,Duplicate" segun el tipo de rol
            self = this;
            var modelrelated = this.dataset.model;
            var resultcreate = true;
            var resultdelete = true;
            var resultwrite = true;

            //Chequeando los permisos para el "Create"
            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultcreate = result;
            });

            if (!resultcreate){
                this.options.addable = resultcreate;
                //this.options.duplicate = resultcreate;
            }

            //Chequeando los permisos para el "Delete"
            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'unlink', false]
            }).then(function (result) {
                resultdelete = result;
            });

            if (!resultdelete){
                this.options.deletable = resultdelete;
            }

            //Chequeando los permisos para el "Edit", "IsClarkGable"
            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'write', false]
            }).then(function (result) {
                resultwrite = result;
            });

            if (!resultwrite){
                this.options.editable = resultwrite;
            }
            //-END-

            if(this.widget_parent && this.widget_parent.widget_parent && this.widget_parent.widget_parent.o2m != undefined && this.widget_parent.widget_parent.o2m.field.relation_field != undefined){
                var relation_field = this.widget_parent.widget_parent.o2m.field.relation_field;

                function iter_children(childs){
                    var end = false;
                    for(index in childs){
                        var child = childs[index];
                        if(child.tag != 'field'){
                            var res = iter_children(child.children);
                            if(res == true){
                                end = true;
                                break;
                            }
                        } else if(child.attrs.name == relation_field){
                            child.attrs.modifiers = "{\"required\": false, \"invisible\": true, \"invalid\": false}";
                            child.attrs.required = "0";
                            end = true;
                            break;
                        }
                    }
                    return end;
                }
                iter_children(data.arch.children);
            }
            this._super(data, grouped);

            if (this.dataset.index == null){
            	var widget_id = this.widget_parent ? this.widget_parent.$element[0].id : '';
                $('#ui-dialog-title-' + widget_id).text(_t("Create: ") + this.fields_view.arch.attrs.string || this.fields_view.name);
            }
            /*if(data.toolbar && data.toolbar['action']){
                var container = this.$element.find('.oe_form_buttons');
                var actions = data.toolbar['action'];
                var self = this;
                _(actions).each(function(action){
                    var button = $('<button>').attr({
                        "type": "button",
                        "class": "oe_button"
                    }).click(function (e) {
                        e.stopPropagation();
                        console.log(action);
                        self.sidebar.on_item_action_clicked({action: action});
                    }).text(action.label);
                    container.append(button);
                });
            }*/
        },
        open_defaults_dialog: function () {
            var self = this;
            var fields = _.chain(this.fields).map(function (field, name) {
                var value = field.get_value();
                // ignore fields which are empty, invisible, readonly, o2m
                // or m2m
                if (!value
                        || field.invisible
                        || field.readonly
                        || field.field.type === 'one2many'
                        || field.field.type === 'many2many') {
                    return false;
                }
                var displayed;
                switch(field.field.type) {
                case 'selection':{
                    values = field.values;
                    if(!values)
                        values = field.field.selection
                    displayed = _(values).find(function (option) {
                            return option[0] === value;
                        })[1];
                    }break;
                case 'many2one':
                    displayed = field.value[1] || value;
                    break;
                default:
                    displayed = value;
                }

                return {
                    name: name,
                    string: field.string,
                    value: value,
                    displayed: displayed,
                    // convert undefined to false
                    change_default: !!field.field.change_default
                }
            }).compact().sortBy(function (field) { return field.string; })
            .value();
            var conditions = _.chain(fields)
                .filter(function (field) { return field.change_default; })
                .value();

            var d = new openerp.web.Dialog(this, {
                title: _t("Set Default"),
                args: {
                    fields: fields,
                    conditions: conditions
                },
                buttons: [
                    {text: _t("Close"), click: function () { d.close(); }},
                    {text: _t("Save default"), click: function () {
                        var $defaults = d.$element.find('#formview_default_fields');
                        var field_to_set = $defaults.val();
                        if (!field_to_set) {
                            $defaults.parent().addClass('invalid');
                            return;
                        }
                        var condition = d.$element.find('#formview_default_conditions').val(),
                            all_users = d.$element.find('#formview_default_all').is(':checked');
                        new openerp.web.DataSet(self, 'ir.values').call(
                            'set_default', [
                                self.dataset.model,
                                field_to_set,
                                self.fields[field_to_set].get_value(),
                                all_users,
                                false,
                                condition || false
                        ]).then(function () { d.close(); });
                    }}
                ]
            });
            d.template = 'FormView.set_default';
            d.open();
        },

        do_save: function(success, prepend_on_create) {
            var self = this;
            return this.mutating_mutex.exec(function() {
                return self.is_initialized.pipe(function() {
                    try {
                        var form_invalid = false,
                            values = {},
                            first_invalid_field = null;
                        for (var f in self.fields) {
                            f = self.fields[f];
                            if (!f.is_valid()) {
                                form_invalid = true;
                                f.update_dom(true);
                                if (!first_invalid_field) {
                                    first_invalid_field = f;
                                }
                            } else if (f.name !== 'id' && (!f.readonly || str_to_boolean(f.get_definition_options().rosend)) && (!self.datarecord.id || f.is_dirty())) {
                                values[f.name] = f.get_value();
                            }
                        }
                        if (form_invalid) {
                            first_invalid_field.focus();
                            self.on_invalid();
                            return $.Deferred().reject();
                        } else {
                            var save_deferral;
                            if (!self.datarecord.id) {
                                save_deferral = self.dataset.create(values).pipe(function(r) {
                                    return self.on_created(r, undefined, prepend_on_create);
                                }, null);
                            } else if (_.isEmpty(values)) {
                                save_deferral = $.Deferred().resolve({}).promise();
                            } else {
                                save_deferral = self.dataset.write(self.datarecord.id, values, {}).pipe(function(r) {
                                    return self.on_saved(r);
                                }, null);
                            }
                            return save_deferral.then(success);
                        }
                    } catch (e) {
                        console.error(e);
                        return $.Deferred().reject();
                    }
                });
            });
        },
        //-Noel-Arreglando bugs de traducciones
        //-Yordan -Agregando mensaje personalizado para los campos invalidos
        on_invalid: function() {
            var msg = "<ul>";
            _.each(this.fields, function(f) {
                if (!f.is_valid()) {
                    msg += "<li>" + f.string + (f.invalidMsg ? ": " + _t(f.invalidMsg) : "") + "</li>";
                }
            });
            msg += "</ul>";
            this.do_warn(_t("The following fields are invalid :"), msg);
        },
		on_processed_onchange: function(response, processed) {
			try {
				var result = response;
				if (result.value) {
					for (var f in result.value) {
						if (!result.value.hasOwnProperty(f)) { continue; }
						var field = this.fields[f];
						// If field is not defined in the view, just ignore it
						if (field) {
							var value = result.value[f];
							if (field.get_value() != value) {
								field.set_value(value);
								field.dirty = true;
								if (!_.contains(processed, field.name)) {
									this.do_onchange(field, processed);
								}
							}
						}
					}
					this.on_form_changed();
				}
				if (!_.isEmpty(result.warning)) {
					var warningTitle = result.warning.title;
					$(QWeb.render("CrashManagerWarning", result.warning)).dialog({
						title: warningTitle != '' && warningTitle != undefined ? warningTitle : '',
						modal: true,
						buttons: [
							{text: _t("Ok"), click: function() { $(this).dialog("close"); }}
						]
					});
				}
				if (result.domain) {
					function edit_domain(node) {
						var new_domain = result.domain[node.attrs.name];
						if (new_domain) {
							node.attrs.domain = new_domain;
						}
						_(node.children).each(edit_domain);
					}
					edit_domain(this.fields_view.arch);
				}
                /**
                 * @autor:peterjunior
                 *
                 * @bug:7616 Mantis_BT Unprocessed code fragment
                 * Problem detected when showing a m2m SearchView that spect 
                 * to deal with the options attribute changed in a onchange call. 
                 * This fragment code was out of scope and never executed
                 */
                if (response.options) {
                    for (var f in response.options) {
                        if (!response.options.hasOwnProperty(f)) { continue; }
                        var field = this.fields[f];
                        // If field is not defined in the view, just ignore it
                        if (field) {
                            var opt = response.options[f];
                            field.options = _.extend(field.options, opt);
                            field.definition_options = field.options;
                        }
                    }
                }
				return $.Deferred().resolve();
			} catch(e) {
				console.error(e);
				return $.Deferred().reject();
			}
		},		
        parse_on_change: function (on_change, widget) {
            var self = this;
            var onchange = _.str.trim(on_change);
            var call = onchange.match(/^\s?(.*?)\((.*?)\)\s?$/);
            if (!call) {
                return null;
            }

            var method = call[1];
            if (!_.str.trim(call[2])) {
                return {method: method, args: [], context_index: null}
            }

            var argument_replacement = {
                'False': function () {return false;},
                'True': function () {return true;},
                'None': function () {return null;},
                'context': function (i) {
                    context_index = i;
                    var ctx = new openerp.web.CompoundContext(self.dataset.get_context(), widget.build_context() ? widget.build_context() : {});
                    return ctx;
                }
            };
            var parent_fields = null, context_index = null;
            var args = _.map(call[2].split(','), function (a, i) {
                var field = _.str.trim(a);

                // literal constant or context
                if (field in argument_replacement) {
                    return argument_replacement[field](i);
                }
                // literal number
                if (/^-?\d+(\.\d+)?$/.test(field)) {
                    return Number(field);
                }
                // form field
                if (self.fields[field]) {
                    var value = self.fields[field].get_on_change_value();
                    return value == null ? false : value;
                }
                // parent field
                var splitted = field.split('.');
                if (splitted.length > 1 && _.str.trim(splitted[0]) === "parent" && self.dataset.parent_view) {
                    if (parent_fields === null) {
                        parent_fields = self.dataset.parent_view.get_fields_values([self.dataset.child_name]);
                    }
                    var p_val = parent_fields[_.str.trim(splitted[1])];
                    if (p_val !== undefined) {
                        return p_val == null ? false : p_val;
                    }
                }
                // string literal
                var first_char = field[0], last_char = field[field.length-1];
                if ((first_char === '"' && last_char === '"')
                    || (first_char === "'" && last_char === "'")) {
                    return field.slice(1, -1);
                }

                if(self.fields[splitted[0]]){
                    var value_opt = self.fields[splitted[0]];
                    for(var i = 1; i < splitted.length; i++){
                        value_opt = value_opt[splitted[i]];
                    }
                    return value_opt;
                }
                throw new Error("Could not get field with name '" + field +
                                "' for onchange '" + onchange + "'");
            });

            return {
                method: method,
                args: args,
                context_index: context_index
            };
        },
        //-Yordan- Dando la posibilidad de llamar una función o accion en el modelo luego de accionar botón save
        on_button_save: function() {
            var self = this;
            return self.do_save().then(function(result) {
                self.do_prev_view({'created': result.created, 'default': 'page'});
                var save_action = self.options.save_action;
                if(save_action != null && (result.result || result.created)){
                    var context = self.dataset.context;
                    var args = [self.datarecord.id];
                    if (save_action.args)
                    	args = args.concat(save_action.args);
                 	args = args.concat(context);
                    self.rpc({
                        url : '/web/dataset/call',
                        async : false
                    }, {
                        model : save_action.model || self.dataset.model,
                        method : save_action.method,
                        args : args
                    }).then(function(result) {
                    	if (result && result.constructor == Object) {
                        	var ncontext = new openerp.web.CompoundContext();
                        	if (self.datarecord) {
                        		ncontext.add({active_id: self.datarecord.id});
                        	}
                        	ncontext.add({active_model: result.model});
                        	ncontext.add(result.context || {});
                        	if(!result.views)
                        		result.views = [[false,'form'],[false,'page']];
                        	result.context = ncontext;
                            self.do_action(result, function () {
                                // reload view
                            	if(self.dataset.parent_view)
                            		self.dataset.parent_view.reload();
                            	else
                            		self.reload();
                            });
                        }else{
                        	self.reload();
                        }
                    });
                };
            });
        },
        //-Noel- Dando la posibilidad de llamar una función en el modelo luego de accionar botón Cancelar
        on_button_cancel: function() {
            var self = this;
            var cancel_action = self.options.cancel_action;
            if(cancel_action != null){
                var context = self.dataset.context;
                var args = [self.datarecord.id];
                if (cancel_action.args)
                	args = args.concat(cancel_action.args);
                args = args.concat({context:context});
                self.rpc({
                    url : '/web/dataset/call',
                    async : false
                }, {
                    model : cancel_action.model || self.dataset.model,
                    method : cancel_action.method,
                    args : args
                }).then(function(result) {
                	if (result && result.constructor == Object) {
                    	var ncontext = new openerp.web.CompoundContext();
                    	if (self.datarecord) {
                    		ncontext.add({active_id: self.datarecord.id});
                    	}
                    	ncontext.add({active_model: result.model});
                    	ncontext.add(result.context || {});
                    	if(!result.views)
                    		result.views = [[false,'form'],[false,'page']];
                    	result.context = ncontext;
                        self.do_action(result, function () {
                            // reload view
                        	if(self.dataset.parent_view)
                        		self.dataset.parent_view.reload();
                        	else
                        		self.reload();
                        });
                    }else{
                    	self.reload();
                    }
                });
            };
            this._super.apply(this, arguments);
        },
        on_record_loaded: function(record) {
            if (!record || this.form_template == "PageView") {
                return this._super.apply(this, arguments);
            }
            var resultwrite = this.options.editable || true;
            var self = this;
            if(this.options.datarecord && !record.id){
	        	Object.keys(this.options.datarecord).forEach(function(key) {

                    if ($.inArray(key,self.options.duplicate.exceptions) === -1){
		            	record[key] = self.options.datarecord[key]
		            }
                });
	        }
            if(this.widget_parent.on_mode_switch){
                var self = this;
                if(record.id){
                    this.rpc({
                        url: '/web/dataset/search_read',
                        async: false
                    },{
                        model: 'ir.model',
                        fields: ['osv_memory'],
                        domain: [['model', '=', this.dataset.model]]
                    }, function (result) {
                        if(result.records[0]['osv_memory'] == false){
                            openerp.connection.rpc({
                                url: '/web/dataset/call',
                                async: false
                            }, {
                                model: self.dataset.model,
                                method: 'check_access_rule',
                                args: [[record.id], 'write']
                            },function() {
                                resultwrite = true;
                            }, function(a,e) {
                                //e.preventDefault();
                                a.preventDialog = true;
                                resultwrite = false;
                            });
                        }
                    },function(a,e){
                            a.preventDialog = true;
                    });
                }

                if(this.options && (this.options.readonly == true || resultwrite == false)){
                    this.do_warn("Form", _t("The record could not be edited. Switching to the Page View"), true);
                    if(this.widget_parent.on_mode_switch){
                      return this.widget_parent.on_mode_switch('page');
                    }
                }
            }
            if(this.options && this.options.modifiers && this.options.modifiers.readonly){
                var values = {};
                for(elem in record){
                    values[elem] = {value: record[elem]};
                }
                var opt = openerp.web.form.compute_domain(this.options.modifiers.readonly, values);
                if(opt == true){
                    this.do_warn("Form", _t("The record could not be edited. Switching to the Page View"), true);
                    var manager = this.widget_parent;
                    if(this.dataset.parent_view && this.dataset.parent_view.fields[this.dataset.child_name] && this.dataset.parent_view.fields[this.dataset.child_name].viewmanager){
                        manager = this.dataset.parent_view.fields[this.dataset.child_name].viewmanager;
                    }
                    manager.on_mode_switch('page');
                    return $.Deferred().reject();
                }
            }
            return this._super.apply(this, arguments);
        }
    });

    openerp.web.PageView.include({
	    on_record_loaded: function(record) {
	    	var self = this;
	    	var need_refresh = false;
	    	if(this.options && this.options.modifiers){
	        	var values = {};
                for(elem in record){
                    values[elem] = {value: record[elem]};
                }
                for (var a in this.options.modifiers) {
                    var opt = openerp.web.form.compute_domain(this.options.modifiers[a], values);
                    if(this.options[a] != undefined){
                        if(this.options[a] != opt){
                            need_refresh = true;
                            this.options[a] = opt;
                        }
                    } else{
                        need_refresh = true;
                        this.options[a] = opt;
                    }
                }
            }
            if(need_refresh){
	            $.when(this.init_view()).then(function() {
	                for (var f in record) {
	                    var field = self.fields[f];
	                    // If field is not defined in the view, just ignore it
	                    if (field) {
	                        var value = record[f];
	                        if (field.get_value() != value) {
	                            field.set_value(value);
	                            field.dirty = true;
	                        }
	                    }
	                }
	            });
	        }
	    	return this._super.apply(this, arguments);
	    },
	    on_button_duplicate: function() {
            var self = this;
            var def = $.Deferred();

            if (this.options.duplicate.dont_create){

            	_(this.fields).each(function (field, f) {
		            if ($.inArray(f,self.options.duplicate.exceptions) != -1){
		            	self.datarecord[f] = undefined;
		            }
		        });
	           self.datarecord['id'] = undefined;
	           $.when(this.has_been_loaded).then(function() {

	           		res = self.do_action({

			            res_model : self.model,
			            res_id: false,
			            views : [[false, 'list'],[false, 'form'],[false, 'page']],
			            type : 'ir.actions.act_window',
			            flags : {
			                datarecord : self.datarecord,
			                exceptions : self.options.duplicate.exceptions,
			                default_view : 'form'
			            }

			        });
	            });


            }else{

            	$.when(this.has_been_loaded).then(function() {
	                self.dataset.call('copy', [self.datarecord.id, {}, self.dataset.context]).then(function(new_id) {
	                    return self.on_created({ result : new_id });
	                }).then(function() {
	                    return self.do_switch_view('form');
	                }).then(function() {
	                    def.resolve();
	                });
	            });

	        }
            return def.promise();
        }
	});

    openerp.web.ListView.include({
        options_for: function(record){
            var opt = _.clone(this.options);
            if(this.options && this.options.modifiers){
                var values = {};
                for(elem in record.attributes){
                    values[elem] = {value: record.attributes[elem]};
                }
                for (var a in this.options.modifiers) {
                    opt[a] = openerp.web.form.compute_domain(this.options.modifiers[a], values);
                }
            }
            return opt;
        },

	    do_delete: function (ids) {
	        if (!(ids.length && confirm(_t("Do you really want to remove these records?")))) {
	            return;
	        }
	        var self = this;
	        return $.when(this.dataset.unlink(ids)).then(function () {
	        	self.reload_content();
	            self.configure_pager(self.dataset);
	            self.compute_aggregates();
	        });
	    },

        on_loaded: function(data, grouped) {
            var custom_actions = null;
            if(this.parsed_options){
                this.row_options = _.extend(this.options, _.clone(this.parsed_options));
                custom_actions = this.parsed_options.custom_actions;
            } else{
                if(data.arch.attrs.options){
                    var opt = JSON.parse(data.arch.attrs.options);
                    this.options = _.extend(this.options, opt);
                    this.parsed_options = _.clone(this.options);
                    custom_actions = this.options.custom_actions;
                }
            }
            custom_actions = this.options.custom_actions;
            if(this.options.action && this.options.action.context){
                this.options = _.extend(this.options, this.options.action.context);
            }

            var self = this;
           	var result = self.check_access();
           	var resultwrite = this.options.isClarkGable || true;
           	if(result && !result[2])
           		resultwrite = false;

            this._super(data, grouped);

            var container = this.$element.find('.oe-actions');

            //-Liber- Adicionando la posibilidad de que se especifique cuales acciones se quieren mostrar
            //        en el listview. Por defecto no se muestran ninguna. Ver manual de usuario.
            var show_actions = (_.has(this.options,'show_actions')) ? this.options.show_actions : false;
			if((_.isBoolean(show_actions) && show_actions))
				this.add_actions_to_listview(data, container);
            else
				if((_.isArray(show_actions) && !_.isEmpty(show_actions)))
				{
					var trans_actions = [];
					_.each(show_actions, function(item){
						trans_actions[trans_actions.length] = openerp.df_base_web.utils._st(item);
					});
					this.add_actions_to_listview(data, container, trans_actions);
				}

            if(custom_actions != null && resultwrite && (!self.widget_parent || !self.widget_parent.widget_parent.force_readonly)){
                _(custom_actions).each(function(action) {
                    var button = $('<button>').attr({
                        "type" : "button",
                        "class" : "oe_button"
                    }).css({
                        "margin-right":"3px"
                    }).click(function(e) {
                        e.stopPropagation();
                        var args = [self.get_selected_ids()];
                        if (action.args)
                        	args = args.concat(action.args);

                        self.rpc('/web/dataset/call', {
                            model : action.model || self.dataset.model,
                            method : action.method,
                            args :args,
                        }).then(function(result) {
                        	if (result && result.constructor == Object) {
                            	var ncontext = new openerp.web.CompoundContext();
                            	if (self.get_selected_ids()) {
                            		ncontext.add({
                            			active_id: self.get_selected_ids()[0],
                            			active_ids: self.get_selected_ids(),
                            		});
                            	}
                            	ncontext.add({active_model: action.model || self.dataset.model});
                            	ncontext.add(result.context || {});
                            	if(!result.views)
                            		result.views = [[false,'form'],[false,'page']];
                            	result.context = ncontext;
                            	if(self.dataset.parent_view)
                            		self.dataset.parent_view.do_save();
                                self.do_action(result, function () {
                                    // reload view
                                	if(self.dataset.parent_view)
                                		self.dataset.parent_view.reload();
                                	else
                                		self.reload();
                                });
                            }else{
                            	self.reload();
                            }
                        });
                    }).text(openerp.df_base_web.utils._st(action.label));
                    container.append(button);
                });
            }
        },

        //-Liber- Filtrando las acciones que serán mostradas en el listview.
        //        El evento click de estas acciones será el mismo que el correspondiente en el sidebar.
		add_actions_to_listview: function(data, container, except){
			if(!container)
				var container = this.$element.find('.oe-actions');
			if(!except)
				var except = [];
			if(this.sidebar && data.toolbar && data.toolbar['action'] && this.options && this.options.sidebar != false){
				var actions = data.toolbar['action'];
				var self = this;
				_(actions).each(function(act){
					var action = act;
					if(act.action){
						action = act.action;
					}
					if(_.isEmpty(action.name))
						return;
					var callback = function(e){
												e.stopPropagation();
												self.sidebar.on_item_action_clicked({action: action});
											};
					if(_.isEmpty(except))
						self.add_button_to_listview(action.name, container, callback);
					else {
						if(_.contains(except, action.name))
							self.add_button_to_listview(action.name, container, callback);
					}
				});
			}
		},

		//-Liber- Función que permite adicionar al listview, un botón y su manejador del evento click.
		add_button_to_listview: function(label,container, callback){
			var button = $('<button>').attr({
				"type": "button",
				"class": "oe_button"
			}).css({
				"margin-right":"3px"
			}).click(callback).text(_t(label));
			container.append(button);
		},

		setup_columns: function (fields, grouped) {
            var domain_computer = openerp.web.form.compute_domain;

            var noop = function () { return {}; };
            var field_to_column = function (field) {
                var name = field.attrs.name;
                var column = _.extend({id: name, tag: field.tag},
                        fields[name], field.attrs);
                // modifiers computer
                if (column.modifiers) {
                    var modifiers = JSON.parse(column.modifiers);
                    column.modifiers_for = function (fields) {
                        if (!modifiers.invisible) {
                            return {};
                        }
                        return {
                            'invisible': domain_computer(modifiers.invisible, fields)
                        };
                    };
                    if (modifiers['tree_invisible']) {
                        column.invisible = '1';
                    } else {
                        delete column.invisible;
                    }
                } else {
                    column.modifiers_for = noop;
                }

                if(typeof(column.options) == "string"){
					column.options = JSON.parse(column.options);
					if(_.isUndefined(column.options.sortable))
						column.options.sortable = true;
				}
                return column;
            };

            this.columns.splice(0, this.columns.length);
            this.columns.push.apply(
                    this.columns,
                    _(this.fields_view.arch.children).map(field_to_column));
            if (grouped) {
                this.columns.unshift({
                    id: '_group', tag: '', string: _t("Group"), meta: true,
                    modifiers_for: function () { return {}; }
                }, {
                    id: '_count', tag: '', string: '#', meta: true,
                    modifiers_for: function () { return {}; }
                });
            }

            this.visible_columns = _.filter(this.columns, function (column) {
                return column.invisible !== '1';
            });

            this.aggregate_columns = _(this.visible_columns)
                    .map(function (column) {
                if (column.type !== 'integer' && column.type !== 'float') {
                    return {};
                }
                var aggregation_func = column['group_operator'] || 'sum';
                if (!(aggregation_func in column)) {
                    return {};
                }

                return _.extend({}, column, {
                    'function': aggregation_func,
                    label: column[aggregation_func]
                });
            });
        },
        do_button_action: function (name, id, callback) {
        	var self = this;
        	var action = _.detect(this.columns, function (field) {
	            return field.name === name;
	        });
	        if (!action) { return; }
	        if ('confirm' in action && !window.confirm(action.confirm)) {
	            return;
	        }

	        var c = new openerp.web.CompoundContext();
	        c.set_eval_context(_.extend({
	            active_id: id,
	            active_ids: [id],
	            active_model: this.dataset.model
	        }, this.records.get(id).toContext()));
	        if (action.context) {
	            c.add(action.context);
	        }
	        action.context = c;
	        $.when(this.do_execute_action(action, this.dataset, id, callback)).then(function(){
	        	self.reload_content();
	        });
        },

	    //-Yordan- Separando el chequeo de permisos para poder redefinirlo en las clases hijas
        check_access: function(){
        	var modelrelated = this.dataset.model;
            var resultcreate = true;
            var resultdelete = true;
            var resultwrite = true;

            //Chequeando los permisos para el "Create"
            this.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultcreate = result;
            });

            if (!resultcreate){
                this.options.addable = resultcreate;
            }

            //Chequeando los permisos para el "Delete"
            this.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'unlink', false]
            }).then(function (result) {
                resultdelete = result;
            });

            if (!resultdelete){
                this.options.deletable = resultdelete;
            }

            //Chequeando los permisos para el "Edit", "IsClarkGable"
            this.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'write', false]
            }).then(function (result) {
                resultwrite = result;
            });

            if (!resultwrite){
                this.options.isClarkGable = resultwrite;
            }
            return [true,resultcreate,resultwrite,resultdelete];
        },
        //-END-
        pad_columns: function (count, options) {
            options = options || {};
            // padding for action/pager header
            var $first_header = this.$element.find('thead tr:first th');
            var colspan = $first_header.attr('colspan');
            if (colspan) {
                if (!this.previous_colspan) {
                    this.previous_colspan = colspan;
                }
                $first_header.attr('colspan', parseInt(colspan, 10) + count);
            }
            // Padding for column titles, footer and data rows
            var $rows = this.$element
                    .find('.oe-listview-header-columns, tr:not(thead tr)')
                    .not(options['except']);
            var newcols = new Array(count+1).join('<td class="oe-listview-padding" width="1"></td>');
            if (options.position === 'before') {
                $rows.prepend(newcols);
            } else {
                $rows.append(newcols);
            }
        },
    });

    openerp.web.ListView.List.include({
        render_record: function (record) {
            var index = this.records.indexOf(record),
                 self = this;
            // FIXME: context dict should probably be extracted cleanly
            return QWeb.render('ListView.row', {
                columns: this.columns,
                options: this.options,
                row_options: self.view.options_for(record),
                record: record,
                row_parity: (index % 2 === 0) ? 'even' : 'odd',
                view: this.view,
                render_cell: function () {
                    return self.render_cell.apply(self, arguments); },
                edited: !!this.edition_form
            });
        },
        pad_table_to: function (count) {
            if (this.records.length >= count ||
                    _(this.columns).any(function(column) { return column.meta; })) {
                return;
            }
            var cells = [];
            if (this.options.selectable && this.view.options.selectable != null) {
                cells.push('<th class="oe-record-selector"></td>');
            }
            if (this.options.isClarkGable && this.view.options.isClarkGable != false) {
                cells.push('<th class="oe-record-edit-link"></td>');
            }
            _(this.columns).each(function(column) {
                if (column.invisible === '1') {
                    return;
                }
                if (column.tag === 'button') {
                    cells.push('<td class="oe-button" title="' + column.string + '">&nbsp;</td>');
                } else {
                    cells.push('<td title="' + column.string + '">&nbsp;</td>');
                }
            });
            if (this.options.deletable && this.view.options.deletable != null) {
                cells.push('<td class="oe-record-delete"><button type="button" style="visibility: hidden"> </button></td>');
            }
            cells.unshift('<tr>');
            cells.push('</tr>');

            var row = cells.join('');
            this.$current
                .children('tr:not([data-id])').remove().end()
                .append(new Array(count - this.records.length + 1).join(row));
            this.refresh_zebra(this.records.length);
        },
        cancel_pending_edition: function () {
            var self = this, cancelled = $.Deferred();
            if (!this.edition) {
                cancelled.resolve();
                return cancelled.promise();
            }
            if (this.edition_id != null && this.records.length > 0) {
                this.reload_record(self.records.get(this.edition_id)).then(function () {
                    cancelled.resolve();
                });
            } else {
                cancelled.resolve();
            }
            cancelled.then(function () {
                self.view.unpad_columns();
                self.edition_form.stop();
                self.edition_form.$element.remove();
                delete self.edition_form;
                delete self.edition_id;
                delete self.edition;
            });
            if (this.records.length > 0) {
                this.pad_table_to(5);
            }
            return cancelled.promise();
        }
    });

    openerp.web.form.One2ManyListView.include({
        do_add_record: function () {
            if (this.options.editable) {
                this._super.apply(this, arguments);
            } else {
                var self = this;
                var opts = this.o2m.definition_options;
                var pop = new openerp.web.form.SelectCreatePopup(this);
                pop.on_default_get.add(self.dataset.on_default_get);

                //permitir levantar una vista especifica de formulario
                var form_view_options = _.extend({
                    'not_interactible_on_create':true
                }, opts['form_view_options'] || {});
                if(form_view_options['view_id']){
                    var view_id = false;
                    var splitted = form_view_options['view_id'].split('.');
                    self.rpc({
                        url: '/web/dataset/call',
                        async: false
                    }, {
                        model: 'ir.model.data',
                        method: 'get_object_reference',
                        args: [splitted[0], splitted[1]]
                    }).then(function (result) {
                        view_id = result[1];
                    });
                    form_view_options['view_id']=view_id;
                }

                var title = this.name;
	            if(title == "undefined" || title == undefined){
	            	title = self.o2m.field.string;
	            }
                /*var form_name = self.name;
                if(self.o2m.field.views.form){
                	form_name = self.o2m.field.views.form.arch.attrs.string;
                }
                if(form_view_options['string']){
                	form_name = form_view_options['string'];
                }*/

                var alternative_form_view = self.o2m.field.views ? self.o2m.field.views["form"] : undefined;
                if(alternative_form_view != undefined && alternative_form_view.fields[self.o2m.field.relation_field] != undefined){
                    delete alternative_form_view.fields[self.o2m.field.relation_field];
                }

                pop.select_element(
                    self.o2m.field.relation,
                    {
                        title: _t("Create: ") + title,
                        initial_view: "form",
                        alternative_form_view: alternative_form_view,
                        create_function: function(data, callback, error_callback) {
                            return self.o2m.dataset.create(data).then(function(r) {
                                self.o2m.dataset.set_ids(self.o2m.dataset.ids.concat([r.result]));
                                self.o2m.dataset.on_change();
                            }).then(callback, error_callback);
                        },
                        read_function: function() {
                            return self.o2m.dataset.read_ids.apply(self.o2m.dataset, arguments);
                        },
                        parent_view: self.o2m.view,
                        child_name: self.o2m.name,
                        form_view_options: form_view_options
                    },
                    self.o2m.build_domain(),
                    self.o2m.build_context()
                );
                pop.on_select_elements.add_last(function() {
                    self.o2m.reload_current_view();
                });
            }
        },
        do_activate_record: function(index, id) {
            var self = this;
            var pop = new openerp.web.form.FormOpenPopup(self.o2m.view);
            title = self.name;
            if(title == "undefined" || title == undefined){
            	title = self.o2m.field.string;
            }
            var form_view_options = _.extend({
                title: _t("Open: ") + title,
                auto_write: false,
                alternative_form_view: self.o2m.field.views ? self.o2m.field.views["form"] : undefined,
                parent_view: self.o2m.view,
                child_name: self.o2m.name,
                read_function: function() {
                    return self.o2m.dataset.read_ids.apply(self.o2m.dataset, arguments);
                },
                form_view_options: {'not_interactible_on_create':true},
                readonly: self.o2m.is_readonly()
            }, this.o2m.options.form_view_options || {});

            pop.show_element(self.o2m.field.relation, id, self.o2m.build_context(), form_view_options);
            pop.on_write.add(function(id, data) {
                self.o2m.dataset.write(id, data, {}, function(r) {
                    self.o2m.reload_current_view();
                });
            });
        }
    });

    openerp.web.form.Many2ManyListView.include({
    	//-Yordan- Redefiniendo los permisos para que permita adicionar no crear en los m2m
    	check_access: function(){

    		if(!this.m2m_field.is_readonly()){
    			var result = this._super();
    			var resultmode = true;
    			this.rpc({
                	url: '/web/dataset/call',
                	async: false
            	}, {
                	model: 'ir.model.access',
                	method: 'check',
                	args: [this.dataset.model, 'read', false]
            	}).then(function (result) {
                	resultmode = result;
            	});
    			if(resultmode)
    				this.options.addable = _t("Add");
    			result[0]=resultmode;
    			return result;
    		}else{
    			this.options.selectable=false;
    			this.options.addable=null;
    			this.options.deletable=false;
    			this.options.isClarkGable=false;
    			this.options.editable=false;
    			return [true,false,false,false];
    		}
    	},
    	on_loaded: function (data, grouped) {
    		if(this.m2m_field.is_readonly())
    			this.options.editable = data.arch.attrs.editable = false;
    		return this._super(data, grouped);
    	},
    	//-END-
        do_add_record: function () {
            var opts = this.m2m_field.definition_options;
            var pop = new openerp.web.form.SelectCreatePopup(this);
            var self = this;
            self.nocreate = opts.nocreate;
            var resultmode = true;
            var modelrelated = this.dataset.model;

            self.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultmode = result;
            });

            //permitir levantar una vista especifica de listado
            var list_view_options = _.extend({
                'addable' :  self.nocreate?null: resultmode? _t("Create") : null
            }, opts['list_view_options'] || {});
            if(list_view_options['view_id']){
                var view_id = false;
                var splitted = list_view_options['view_id'].split('.');
                self.rpc({
                    url: '/web/dataset/call',
                    async: false
                }, {
                    model: 'ir.model.data',
                    method: 'get_object_reference',
                    args: [splitted[0], splitted[1]]
                }).then(function (result) {
                    view_id = result[1];
                });
                list_view_options['view_id']=view_id;
            }
            var list_domain = false;
            var list_context = this.m2m_field.build_context();
            if(list_view_options['context']){
                list_context.add(new openerp.web.CompoundContext(list_view_options['context'] || {}));
            }

            if(list_view_options['domain']){
                list_domain = list_view_options['domain'];
                self.rpc({
                    url: '/web/tools/build_domain',
                    async: false
                }, {
                    domain: list_domain
                }, function (domain) {
                    list_domain = new openerp.web.CompoundDomain(domain);
                    var eval_context = _.extend(self.m2m_field._build_view_fields_values(), self.m2m_field.view.dataset.context);
                    list_domain.set_eval_context(eval_context);
                });
            } else{
                list_domain = this.m2m_field.build_domain();
            }
            var title = this.name;
            if(title == "undefined" || title == undefined){
            	title = self.m2m_field.field.string;
            }
            pop.select_element(
               this.model,
               {
                    title: _t("Add: ") + title,
                    list_view_options: list_view_options
               },
               new openerp.web.CompoundDomain(list_domain, ["!", ["id", "in", this.m2m_field.dataset.ids]]),
               list_context
            );

            pop.on_select_elements.add(function(element_ids) {
                _.each(element_ids, function(element_id) {
                    if(! _.detect(self.dataset.ids, function(x) {return x == element_id;})) {
                        self.dataset.set_ids([].concat(self.dataset.ids, [element_id]));
                        self.m2m_field.on_ui_change();
                        self.reload_content();
                    }
                });
            });
        },
        do_activate_record: function(index, id) {
            var self = this;
            var pop = new openerp.web.form.FormOpenPopup(this);
            var title = self.name;
            if(title == "undefined" || title == undefined){
            	title = self.m2m_field.field.string;
            }
            var form_view_options = _.extend({
                title: _t("Open: ") + title,
                readonly: this.widget_parent.is_readonly()
            }, this.m2m_field.options.form_view_options || {});
            pop.show_element(this.dataset.model, id, this.m2m_field.build_context(), form_view_options);
            pop.on_write_completed.add_last(function() {
                self.reload_content();
            });
        }
    });

    openerp.web.form.SelectCreatePopup.include({
        new_object: function() {
            var self = this;
            if (this.searchview) {
                this.searchview.hide();
            }
            if (this.view_list) {
                this.view_list.$element.hide();
            }
            this.dataset.index = null;
            var view_id = false;
            if(self.options.form_view_options){
                view_id = self.options.form_view_options.view_id || false;
            }
            this.view_form = new openerp.web.FormView(this, this.dataset, view_id, self.options.form_view_options || false);
            if (this.options.alternative_form_view) {
                this.view_form.set_embedded_view(this.options.alternative_form_view);
            }
            this.view_form.appendTo(this.$element.find("#" + this.element_id + "_view_form"));
            this.view_form.on_loaded.add_last(function() {
                var $buttons = self.view_form.$element.find(".oe_form_buttons");
                $buttons.html(QWeb.render("SelectCreatePopup.form.buttons", {widget:self}));
                var $nbutton = $buttons.find(".oe_selectcreatepopup-form-save-new");
                $nbutton.click(function() {
                    $.when(self.view_form.do_save()).then(function() {
                        self.view_form.reload_mutex.exec(function() {
                            self.view_form.on_button_new();
                        });
                    });
                });
                var $nbutton = $buttons.find(".oe_selectcreatepopup-form-save");
                $nbutton.click(function() {
                    $.when(self.view_form.do_save()).then(function() {
                        self.view_form.reload_mutex.exec(function() {
                            self.check_exit();
                        });
                    });
                });
                var $cbutton = $buttons.find(".oe_selectcreatepopup-form-close");
                $cbutton.click(function() {
                    self.check_exit();
                });
            });
            this.view_form.do_show();
        },
        setup_search_view: function(search_defaults) {
            var self = this;
            if (this.searchview) {
                this.searchview.stop();
            }
            this.searchview = new openerp.web.SearchView(this,
                    this.dataset, false,  search_defaults);
            this.searchview.on_search.add(function(domains, contexts, groupbys) {
                if (self.initial_ids) {
                    self.do_search(domains.concat([[["id", "in", self.initial_ids]], self.domain]),
                        contexts.concat(self.context), groupbys);
                    self.initial_ids = undefined;
                } else {
                    self.do_search(domains.concat([self.domain]), contexts.concat(self.context), groupbys);
                }
            });
            this.searchview.on_loaded.add_last(function () {
                var view_id = false;
                if(self.options.list_view_options){
                    view_id = self.options.list_view_options.view_id || false;
                }
                self.view_list = new openerp.web.form.SelectCreateListView(self,
                        self.dataset, view_id,
                        _.extend({'deletable': false,
                            'selectable': !self.options.disable_multiple_selection
                        }, self.options.list_view_options || {}));
                self.view_list.popup = self;
                self.view_list.appendTo($("#" + self.element_id + "_view_list")).pipe(function() {
                    self.view_list.do_show();
                }).pipe(function() {
                    self.searchview.do_search();
                });
                self.view_list.on_loaded.add_last(function() {
                    var $buttons = self.view_list.$element.find(".oe-actions");
                    $buttons.prepend(QWeb.render("SelectCreatePopup.search.buttons"));
                    var $cbutton = $buttons.find(".oe_selectcreatepopup-search-close");
                    $cbutton.click(function() {
                        self.stop();
                    });
                    var $sbutton = $buttons.find(".oe_selectcreatepopup-search-select");
                    if(self.options.disable_multiple_selection) {
                        $sbutton.hide();
                    }
                    $sbutton.click(function() {
                        self.on_select_elements(self.selected_ids);
                        self.stop();
                    });
                });
            });
            this.searchview.appendTo($("#" + this.element_id + "_search"));
        }
    });

    openerp.web.form.FormOpenPopup.include({
    	show_element: function(model, row_id, context, options) {
            this.model = model;
            this.row_id = row_id;
            this.context = context || {};
            this.options = _.defaults(options || {}, {"auto_write": true});
            this.render_element();
            this.$element.dialog({
                title: options.title || '',
                modal: true,
                width: 960
            });
            this.start();
        },
        setup_form_view: function() {
            var self = this;
            var FormClass = this.options.readonly
                    ? openerp.web.views.get_object('page')
                    : openerp.web.views.get_object('form');
            var view_id = false;
            if(self.options.form_view_options){
                view_id = self.options.form_view_options.view_id || false;
            }
            this.view_form = new FormClass(this, this.dataset,
                        view_id, self.options.form_view_options || false);
            if (this.options.alternative_form_view) {
                this.view_form.set_embedded_view(this.options.alternative_form_view);
            }
            this.view_form.appendTo(this.$element.find("#" + this.element_id + "_view_form"));
            this.view_form.on_loaded.add_last(function() {
                var $buttons = self.view_form.$element.find(".oe_form_buttons");
                $buttons.html(QWeb.render("FormOpenPopup.form.buttons"));
                var $nbutton = $buttons.find(".oe_formopenpopup-form-save");
                $nbutton.click(function() {
                    self.view_form.do_save().then(function() {
                        self.stop();
                    });
                });
                var $cbutton = $buttons.find(".oe_formopenpopup-form-close");
                $cbutton.click(function() {
                    self.stop();
                });
                if (self.options.readonly) {
                    $nbutton.hide();
                    $cbutton.text(_t("Close"));
                }
                self.view_form.do_show();
            });
            this.dataset.on_write.add(this.on_write);
        },
        show_element: function(model, row_id, context, options) {
            this.model = model;
            this.row_id = row_id;
            this.context = context || {};
            this.options = _.defaults(options || {}, {"auto_write": true});
            this.render_element();
            this.$element.dialog({
                title: options.title || '',
                modal: true,
                width: 960
                //height: 600
            });
            this.start();
        }
    });

    //-Noel-Arreglando bugs de traducciones
    //-Liber- Adicionando capitalización al título y que la ventana sea modal.
    //          Las futuras redefiniciones a los métodos del componente
    //          openerp.web.CrashManager deben realizarse en el objeto crash_ext
    var crash_ext = {
        on_managed_error: function(error) {
            //-Liber- No se mostrará la ventana de diálogo si al objeto error
            //          se le especifica la propiedad preventDialog en true
            if(!error.preventDialog) {
                $('<div>' + QWeb.render('CrashManagerWarning',
                    {error: error}) + '</div>').dialog({
                        title: _t(_.str.capitalize(error.type)),
                        modal: true,
                        buttons: [
                            {text: _t("Ok"), click: function() { $(this).dialog("close"); }}
                        ]
                    });
            }
        },
        on_traceback: function(error) {
            var self = this;
            var buttons = {};
            if (openerp.connection.openerp_entreprise) {
                buttons[_t("Send OpenERP Enterprise Report")] = function() {
                    var $this = $(this);
                    var issuename = $('#issuename').val();
                    var explanation = $('#explanation').val();
                    var remark = $('#remark').val();
                    // Call the send method from server to send mail with details
                    new openerp.web.DataSet(self, 'publisher_warranty.contract').call_and_eval('send', [error.data,explanation,remark,issuename]).then(function(result){
                        if (result === false) {
                            alert(_t('There was a communication error.'))
                        } else {
                            $this.dialog('close');
                        }
                    });
                };
                buttons[_t("Dont send")] = function() {
                    $(this).dialog("close");
                };
            } else {
                buttons[_t("Ok")] = function() {
                    $(this).dialog("close");
                };
            }
            var dialog = new openerp.web.Dialog(this, {
                title: _t(_.str.capitalize(error.type)),
                width: '80%',
                height: '50%',
                min_width: '800px',
                min_height: '600px',
                modal: true,
                buttons: buttons
            }).open();
            dialog.$element.html(QWeb.render('CrashManagerError', {session: openerp.connection, error: error}));
        }
    };
    openerp.web.CrashManager.include({
        on_managed_error: crash_ext.on_managed_error,
        on_traceback: crash_ext.on_traceback
    });
    //-END-

    //-Liber- Actualizando la instancia de openerp.web.CrashManager para que sean ejecutadas
    //          en todo momento las redefiniciones a este componente
    openerp.web.WebClient.include({
        show_common: function() {
            var self = this;
            console.log(this.crashmanager)
            if (!this.crashmanager) {
                this.crashmanager =  new openerp.web.CrashManager();
                openerp.connection.on_rpc_error.add(this.crashmanager.on_rpc_error);
                window.onerror = function (message, file, line) {
                    self.crashmanager.on_traceback({
                        type: _t("Client Error"),
                        message: message,
                        data: {debug: file + ':' + line}
                    });
                }
            } else {
                this.crashmanager.on_managed_error = crash_ext.on_managed_error;
                this.crashmanager.on_traceback = crash_ext.on_traceback;
            }
            this.notification = new openerp.web.Notification(this);
            this.notification.appendTo(this.$element);
            this.loading = new openerp.web.Loading(this);
            this.loading.appendTo(this.$element);
        }
    });
    //-END-

    //-Liber- Arreglando incompatibilidad en navegadores modernos cuando se adiciona un Attachment en el sidebar
    openerp.web.form.SidebarAttachments.include({
		on_attachment_changed: function(e) {
			window[this.element_id + '_iframe'] = this.do_update;
			_.extend(window, {id_iframe : this.do_update});
			var $e = $(e.target);
			if ($e.val() != '') {
				this.$element.find('form.oe-binary-form').submit();
				$e.parent().find('input[type=file]').prop('disabled', true);
				$e.parent().find('button').prop('disabled', true).find('img, span').toggle();
			}
		}
	});
	//-END-

    openerp.web.ViewManager.include({
        on_prev_view: function (options) {
            var current_view = this.views_history.pop();
            if(this.dataset.index == null && this.dataset.ids.length != 0){
                if(this.views_ids_history == undefined){
                    this.views_ids_history = [];
                }else{
                    this.dataset.index = 0;
                    var prev_id = this.views_ids_history.pop();
                    for(var index = 0; index < this.dataset.ids.length; index++){
                        if(this.dataset.ids[index] == prev_id){
                            this.dataset.index = index;
                            break;
                        }
                    }
                }
            }
            var previous_view = this.views_history[this.views_history.length - 1];
            if(previous_view == undefined && options != undefined){
            	previous_view = options['default'];
        	}
            if (options && options.created && current_view === 'form' && previous_view === 'list') {
                // APR special case: "If creation mode from list (and only from a list),
                // after saving, go to page view (don't come back in list)"
                return this.on_mode_switch('page');
            } else if (options && options.created && !previous_view && this.action && this.action.flags.default_view === 'form') {
                // APR special case: "If creation from dashboard, we have no previous view
                return this.on_mode_switch('page');
            }
            return this.on_mode_switch(previous_view, true);
        }
    });

    openerp.web.ViewManagerAction.include({
        do_push_state: function(state) {
            if(this.views_ids_history == undefined){
                this.views_ids_history = [];
            }
            this.views_ids_history.push(state.id);
            if (this.widget_parent && this.widget_parent.do_push_state) {
				this.widget_parent.do_push_state(state);
			}
        },
        display_title: function () {
            var view = this.views[this.active_view];
            if (view && view.controller &&
            		view.controller.fields_view &&
            		view.controller.fields_view.arch &&
            		view.controller.fields_view.arch.string) {
                // ick
                var title = view.controller.fields_view.arch.attrs.string;
                if(view.view_type == "form"){
                    title = _t("Create: ") + title;
                }
                return title;
            }
            return this._super();
        }
    });

/**
 * @autor:peterjunior
 *
 * DashBoard are defined in web_dashboard module that isn't a dependenci of df_base_web,
 * we must ensure that this class exist before redefining
 */
if (openerp.web.form.DashBoard) {
	//-Yordan -Agregando validacion de seguridad a las vista DashBoard
	openerp.web.form.DashBoard.include({
		init: function(view, node) {
			var self = this;
			_.each(node.children, function(column, column_index) {
	            _.each(column.children, function(action, action_index) {
	            	var resultcreate = true,action_def={};

	                self.rpc({
	                    url: '/web/action/load',
	                    async: false
	                }, {
	                    action_id: parseInt(action.attrs.name, 10)
	                }, function(result) {
	                    action_def = result.result;
	                });

	                if(action_def.type !== "ir.actions.client"){
		                //Chequeando los permisos para el "Create"
		                self.rpc({
		                    url: '/web/dataset/call',
		                    async: false
		                }, {
		                    model: 'ir.model.access',
		                    method: 'check',
		                    args: [action_def.res_model, 'create', false]
		                }).then(function (result) {
		                    resultcreate = result;
		                });

		                if (!resultcreate){
		                	action.attrs.creatable = false;
		                }
		            }
	            });
	        });
			this._super(view, node);
		}
    });
	//-END-
}
    //-Anaelys-Arreglando bugs de traducciones
    //Agrega _t a las cadenas 'Undefined' de los metodos schedule_bar_line_area
    //y schedule_pie para permitir la traduccion de dicho termino
    var COLOR_PALETTE = [
        '#cc99ff', '#ccccff', '#48D1CC', '#CFD784', '#8B7B8B', '#75507b',
        '#b0008c', '#ff0000', '#ff8e00', '#9000ff', '#0078ff', '#00ff00',
        '#e6ff00', '#ffff00', '#905000', '#9b0000', '#840067', '#9abe00',
        '#ffc900', '#510090', '#0000c9', '#009b00', '#75507b', '#3465a4',
        '#73d216', '#c17d11', '#edd400', '#fcaf3e', '#ef2929', '#ff00c9',
        '#ad7fa8', '#729fcf', '#8ae234', '#e9b96e', '#fce94f', '#f57900',
        '#cc0000', '#d400a8'];

    openerp.web_graph.GraphView.include({
        schedule_bar_line_area: function(results) {
            var self = this;
            var group_list,
            view_chart = (self.chart == 'line')?'line':(self.chart == 'area')?'area':'';
            if (!this.group_field || !results.length) {
                if (self.chart == 'bar'){
                    view_chart = (this.orientation === 'horizontal') ? 'barH' : 'bar';
                }
                group_list = _(this.columns).map(function (column, index) {
                    return {
                        group: column.name,
                        text: self.fields[column.name].string,
                        color: COLOR_PALETTE[index % (COLOR_PALETTE.length)]
                    }
                });
            } else {
                // dhtmlx handles clustered bar charts (> 1 column per abscissa
                // value) and stacked bar charts (basically the same but with the
                // columns on top of one another instead of side by side), but it
                // does not handle clustered stacked bar charts
                if (self.chart == 'bar' && (this.columns.length > 1)) {
                    this.$element.text(
                        'OpenERP Web does not support combining grouping and '
                      + 'multiple columns in graph at this time.');
                    throw new Error(
                        'dhtmlx can not handle columns counts of that magnitude');
                }
                // transform series for clustered charts into series for stacked
                // charts
                if (self.chart == 'bar'){
                    view_chart = (this.orientation === 'horizontal')
                            ? 'stackedBarH' : 'stackedBar';
                }
                group_list = _(results).chain()
                        .pluck(this.group_field)
                        .uniq()
                        .map(function (value, index) {
                            var groupval = '';
                            if(value) {
                                groupval = value.toLowerCase().replace(/[\s\/]+/g,'_');
                            }
                            return {
                                group: _.str.sprintf('%s_%s', self.ordinate, groupval),
                                text: value,
                                color: COLOR_PALETTE[index % COLOR_PALETTE.length]
                            };
                        }).value();

                results = _(results).chain()
                    .groupBy(function (record) { return record[self.abscissa]; })
                    .map(function (records) {
                        var r = {};
                        // second argument is coerced to a str, no good for boolean
                        r[self.abscissa] = records[0][self.abscissa];
                        _(records).each(function (record) {
                            var value = record[self.group_field];
                            if(value) {
                                value = value.toLowerCase().replace(/[\s\/]+/g,'_');
                            }
                            var key = _.str.sprintf('%s_%s', self.ordinate, value);
                            r[key] = record[self.ordinate];
                        });
                        return r;
                    })
                    .value();
            }
            var abscissa_description = {
                title: "<b>" + this.fields[this.abscissa].string + "</b>",
                template: function (obj) {
                    return obj[self.abscissa] || _t('Undefined')
                }
            };
            var ordinate_description = {
                lines: true,
                title: "<b>" + this.fields[this.ordinate].string + "</b>"
            };

            var x_axis, y_axis;
            if (self.chart == 'bar' && self.orientation == 'horizontal') {
                x_axis = ordinate_description;
                y_axis = abscissa_description;
            } else {
                x_axis = abscissa_description;
                y_axis = ordinate_description;
            }
            var renderer = function () {
                if (self.$element.is(':hidden')) {
                    self.renderer = setTimeout(renderer, 100);
                    return;
                }
                self.renderer = null;
                var charts = new dhtmlXChart({
                    view: view_chart,
                    container: self.widget_parent.element_id+"-"+self.chart+"chart",
                    value:"#"+group_list[0].group+"#",
                    gradient: (self.chart == "bar") ? "3d" : "light",
                    alpha: (self.chart == "area") ? 0.6 : 1,
                    border: false,
                    width: 1024,
                    tooltip:{
                        template: _.str.sprintf("#%s#, %s=#%s#",
                            self.abscissa, group_list[0].text, group_list[0].group)
                    },
                    radius: 0,
                    color: (self.chart != "line") ? group_list[0].color : "",
                    item: (self.chart == "line") ? {
                                borderColor: group_list[0].color,
                                color: "#000000"
                            } : "",
                    line: (self.chart == "line") ? {
                                color: group_list[0].color,
                                width: 3
                            } : "",
                    origin:0,
                    xAxis: x_axis,
                    yAxis: y_axis,
                    padding: {
                        left: 75
                    },
                    legend: {
                        values: group_list,
                        align:"left",
                        valign:"top",
                        layout: "x",
                        marker: {
                            type:"round",
                            width:12
                        }
                    }
                });
                self.$element.find("#"+self.widget_parent.element_id+"-"+self.chart+"chart").width(
                    self.$element.find("#"+self.widget_parent.element_id+"-"+self.chart+"chart").width()+120);

                for (var m = 1; m<group_list.length;m++){
                    var column = group_list[m];
                    if (column.group === self.group_field) { continue; }
                    charts.addSeries({
                        value: "#"+column.group+"#",
                        tooltip:{
                            template: _.str.sprintf("#%s#, %s=#%s#",
                                self.abscissa, column.text, column.group)
                        },
                        color: (self.chart != "line") ? column.color : "",
                        item: (self.chart == "line") ? {
                                borderColor: column.color,
                                color: "#000000"
                            } : "",
                        line: (self.chart == "line") ? {
                                color: column.color,
                                width: 3
                            } : ""
                    });
                }
                charts.parse(results, "json");
                self.$element.find("#"+self.widget_parent.element_id+"-"+self.chart+"chart").height(
                    self.$element.find("#"+self.widget_parent.element_id+"-"+self.chart+"chart").height()+50);
                charts.attachEvent("onItemClick", function(id) {
                    self.open_list_view(charts.get(id));
                });
            };
            if (this.renderer) {
                clearTimeout(this.renderer);
            }
            this.renderer = setTimeout(renderer, 0);
        },
        schedule_pie: function(result) {
            var self = this;
            var renderer = function () {
                if (self.$element.is(':hidden')) {
                    self.renderer = setTimeout(renderer, 100);
                    return;
                }
                self.renderer = null;
                var chart =  new dhtmlXChart({
                    view:"pie3D",
                    container:self.widget_parent.element_id+"-piechart",
                    value:"#"+self.ordinate+"#",
                    pieInnerText:function(obj) {
                        var sum = chart.sum("#"+self.ordinate+"#");
                        var val = obj[self.ordinate] / sum * 100 ;
                        return val.toFixed(1) + "%";
                    },
                    tooltip:{
                        template:"#"+self.abscissa+"#"+"="+"#"+self.ordinate+"#"
                    },
                    gradient:"3d",
                    height: 20,
                    radius: 200,
                    legend: {
                        width: 300,
                        align:"left",
                        valign:"top",
                        layout: "x",
                        marker:{
                            type:"round",
                            width:12
                        },
                        template:function(obj){
                            return obj[self.abscissa] || _t('Undefined')
                        }
                    }
                });
                chart.parse(result,"json");
                chart.attachEvent("onItemClick", function(id) {
                    self.open_list_view(chart.get(id));
                });
            };
            if (this.renderer) {
                clearTimeout(this.renderer);
            }
            this.renderer = setTimeout(renderer, 0);
        }
    });
    //-END-

    //-Yordan -Agregando validacion de seguridad a las vista Kanban
    openerp.web_kanban.KanbanView.include({
        init: function (parent, dataset, view_id, options) {
            var resultcreate = true,view=false;
            this.rpc({
                url: '/web/view/load',
                async: false
            }, {
                'model': dataset.model,
                'view_id': view_id,
                'view_type': 'kanban'
            }).then(function (result) {
                view = result;
            });
            if(view.arch.attrs.options){
                var opt = JSON.parse(view.arch.attrs.options);
                options = _.extend(options, opt);
            }
            //Chequeando los permisos para el "Create"
            this.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [dataset.model, 'create', false]
            }).then(function (result) {
                resultcreate = result;
            });

            if (!resultcreate){
                options.action_buttons = false;
            }
            this._super(parent, dataset, view_id, options);
        }
    });
    // END

    openerp.web.SearchView.include({
    	on_loaded: function(data) {
    		if(this.options == undefined){
    			this.options = {
    				"searchable": true,
    				"clearable": true,
    				"filterable": true
    			};
    		}
    		if(data.fields_view.arch.attrs.options){
                var opt = JSON.parse(data.fields_view.arch.attrs.options);
                this.options = _.extend(this.options, opt);
            }
            data.fields_view.arch.options = this.options;
            this._super.apply(this,arguments);
    	}
    });

    /**
     * @autor:peterjunior
     *
     * @bug:5790 Mantis_BT Extended Search Filter Problems
     * Problem detected when adding one or more filters conditions in the advanced search filters form
     * and set that not match none of then
     */
    openerp.web.search.ExtendedSearchGroup.include({
        get_domain: function() {
            var props = _(this.widget_children).chain().map(function(x) {
                return x.get_proposition();
            }).compact().value();
            var choice = this.$element.find(".searchview_extended_group_choice").val();
            var op = choice == "all" ? "&" : "|";
            // @bug: 5790 Mantis_BT Extended Search Filter Problems @autor:peterjunior
            return (choice == "none" ? ['!'] : []).concat(
                _.map(_.range(_.max([0,props.length - 1])), function() { return op; }),
                props);
        }
    });

    if(openerp.connection.user_context != undefined){
	    var userlang = openerp.connection.user_context.lang.split('_')[0];
	    if(userlang != 'en'){
	    	var locale_path = '/web_calendar/static/lib/dhtmlxScheduler/sources/locale_'+userlang+'.js';
	    	var recurr_path = '/web_calendar/static/lib/dhtmlxScheduler/sources/locale_recurring_'+userlang+'.js';
	    	$.getScript(locale_path);
	        $.getScript(recurr_path);
	    }
    }
};
