
openerp.df_base_web_utils = function (openerp) {
    var _t = openerp.web._t,
    _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    openerp.df_base_web.utils = {
		//-Liber- Traduciendo entradas con token variables, desde javascript. Las implementaciones
		//        en este archivo deben hacerse después de esta función para que no cambie el número
		//        de línea de la traducción que es necesario para los archivos .po
		_st: function(token){
			return _t(token);
		},
		//-END-

        str_to_boolean: function (inputString){
            if (typeof (inputString) == "string")
                inputString=inputString.toLowerCase();

            switch (inputString){
                case "1":
                case "true":
                case "yes":
                case "y":
                case 1:
                case true:
                    return true;
                    break;

                default: return false;
            }
        },

        VF: function (v1,v2){
            if (v1 && v2)
                return true;
            else
                return false;
        },

        get_separated_decimal_exponent: function(decimal_number){
			exp_value = decimal_number.toExponential().toString();
			decimal_and_exponent = exp_value.split('e')
			return decimal_and_exponent
		},
		commands: {
		    // (0, _, {values})
		    CREATE: 0,
		    'create': function (values) {
		        return [this.CREATE, false, values];
		    },
		    // (1, id, {values})
		    UPDATE: 1,
		    'update': function (id, values) {
		        return [this.UPDATE, id, values];
		    },
		    // (2, id[, _])
		    DELETE: 2,
		    'delete': function (id) {
		        return [this.DELETE, id, false];
		    },
		    // (3, id[, _]) removes relation, but not linked record itself
		    FORGET: 3,
		    'forget': function (id) {
		        return [this.FORGET, id, false];
		    },
		    // (4, id[, _])
		    LINK_TO: 4,
		    'link_to': function (id) {
		        return [this.LINK_TO, id, false];
		    },
		    // (5[, _[, _]])
		    DELETE_ALL: 5,
		    'delete_all': function () {
		        return [5, false, false];
		    },
		    // (6, _, ids) replaces all linked records with provided ids
		    REPLACE_WITH: 6,
		    'replace_with': function (ids) {
		        return [6, false, ids];
		    }
		},
		//-Yordan- metodo para convertir un formato de fecha a una mascara
		date_format_to_mask : function(format){
			return format ? format.replace(/(\\)?(dd?d?d?|MM?M?M?|yy?y?y?|hh?|HH?|mm?|ss?|tt?|S)/g,
	        function (m) {
	            if (m.charAt(0) === "\\") {
	                return m.replace("\\", "");
	            }
	            switch (m) {
		            case "hh":
		            case "HH":
		            case "mm":
		            case "ss":
		            case "yy":
		            case "dd":
		            case "MM":
		                return "00";
		            case "h":
		            case "H":
		            case "m":
		            case "s":
		            case "d":
		            case "M":
		                return "0";
		            case "yyyy":
		                return "0000";
		            case "dddd":
		            	return "SSSSSZZZZ";
		            case "ddd":
		            case "MMM":
		                return "SSS";
		            case "MMMM":
		            	return "SSSSZZZZZZ";
		            case "t":
		                return "S";
		            case "tt":
		                return "SS";
		            default:
		                return m;
		           }
	        }
	        ) : format;
        }
        //-END-
    };

    openerp.web.form.old_compute_domain = openerp.web.form.compute_domain;
    openerp.web.form.compute_domain = function(expr, fields) {
        var stack = [];
        for (var i = expr.length - 1; i >= 0; i--) {
            var ex = expr[i];
            if (ex.length == 1) {
                var top = stack.pop();
                switch (ex) {
                    case '|':
                        stack.push(stack.pop() || top);
                        continue;
                    case '&':
                        stack.push(stack.pop() && top);
                        continue;
                    case '!':
                        stack.push(!top);
                        continue;
                    default:
                        throw new Error(_.str.sprintf(
                            _t("Unknown operator %s in domain %s"),
                            ex, JSON.stringify(expr)));
                }
            }

            var field = fields[ex[0]];
            if (!field) {
                throw new Error(_.str.sprintf(
                    _t("Unknown field %s in domain %s"),
                    ex[0], JSON.stringify(expr)));
            }
            var field_value = field.get_value ? fields[ex[0]].get_value() : fields[ex[0]].value;
            var op = ex[1];
            var val = ex[2];
            if(typeof(val) === "string"){
                var splitted = val.split('.');
                if(splitted[0] == "context"){
                    for(var i = 1; i < splitted.length; i++){
                        val = self.dataset.get_context()[splitted[i]];
                    }
                }
            } else{
                if(field_value instanceof Array && typeof(val) === "number"){
                    field_value = field_value.length;
                }
            }
            switch (op.toLowerCase()) {
                case '=':
                case '==':
                    stack.push(field_value == val);
                    break;
                case '!=':
                case '<>':
                    stack.push(field_value != val);
                    break;
                case '<':
                    stack.push(field_value < val);
                    break;
                case '>':
                    stack.push(field_value > val);
                    break;
                case '<=':
                    stack.push(field_value <= val);
                    break;
                case '>=':
                    stack.push(field_value >= val);
                    break;
                case 'in':
                    if (!_.isArray(val)) val = [val];
                    stack.push(_(val).contains(field_value));
                    break;
                case 'not in':
                    if (!_.isArray(val)) val = [val];
                    stack.push(!_(val).contains(field_value));
                    break;
                default:
                    console.warn(
                        _t("Unsupported operator %s in domain %s"),
                        op, JSON.stringify(expr));
            }
        }
        if(stack.length == 0){
            return expr;
        }
        return _.all(stack, _.identity);
    }

    openerp.web.format_cell_ext = openerp.web.format_cell;
    openerp.web.format_cell = function(row_data, column, options) {
        options = options || {};
        var attrs = {};
        if (options.process_modifiers !== false) {
            attrs = column.modifiers_for(row_data);
        }
        if (attrs.invisible) {
            return '';
        }

        if (column.tag === 'button') {
            column.icon_src = column.icon_src || 'web'
            return _.template(
                '<button type="button" title="<%-title%>" <%=additional_attributes%> >'
                        + '<img src="<%-prefix%>/static/src/img/icons/<%-icon%>.png" alt="<%-alt%>"/>'
                        + '</button>',
                {
                    title : column.string || '',
                    additional_attributes : isNaN(row_data["id"].value)
                            && openerp.web.BufferedDataSet.virtual_id_regex
                                    .test(row_data["id"].value) ? 'disabled="disabled" class="oe-listview-button-disabled"'
                            : '',
                    prefix : openerp.connection.prefix + '/'
                            + column.icon_src,
                    icon : column.icon,
                    alt : column.string || ''
                });
        }
        return openerp.web.format_cell_ext(row_data, column, options);
    }

    //-Daniel (Chino)- Arreglando Problema con el widget datepicker
    $(function($){
        $.datepicker.regional[Date.CultureInfo.name] = {
            closeText: _t('Close'),
            prevText: _t('<Prev'),
            nextText: _t('Next>'),
            currentText: _t('Today'),
            //monthNames: ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'],
            monthNames: Date.CultureInfo.monthNames,
            //monthNamesShort: ['Ene','Feb','Mar','Abr', 'May','Jun','Jul','Ago','Sep', 'Oct','Nov','Dic'],
            monthNamesShort: Date.CultureInfo.abbreviatedMonthNames,
            //dayNames: ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'],
            dayNames: Date.CultureInfo.dayNames,
            //dayNamesShort: ['Dom','Lun','Mar','Mié','Juv','Vie','Sáb'],
            //dayNamesMin: ['Do','Lu','Ma','Mi','Ju','Vi','Sá'],
            dayNamesMin: Date.CultureInfo.shortestDayNames,
            dayNamesShort: Date.CultureInfo.abbreviatedDayNames,
            weekHeader: _t('Wk'),
            //minDate: "-1D",
            //maxDate: "+1M +10D",
            //dateFormat: 'dd/mm/yy',
            dateFormat: Date.CultureInfo.formatPatterns.shortDate,
            firstDay: 1,
            isRTL: false,
            showMonthAfterYear: false,
            yearSuffix: ''
        };
        $.datepicker.setDefaults($.datepicker.regional[Date.CultureInfo.name]);
    });
    //-END-

    openerp.web.BufferedDataSet.include({
    	read_ids: function (ids, fields, options) {
	        var self = this;
	        var to_get = [];
	        _.each(ids, function(id) {
	            var cached = _.detect(self.cache, function(x) {return x.id === id;});
	            var created = _.detect(self.to_create, function(x) {return x.id === id;});
	            if (created) {
	                _.each(fields, function(x) {if (cached.values[x] === undefined)
	                    cached.values[x] = created.defaults[x] || false;});
	            } else {
	                if (!cached || !_.all(fields, function(x) {return cached.values[x] !== undefined}))
	                    to_get.push(id);
	            }
	        });
	        var completion = $.Deferred();
	        var return_records = function() {
	            var records = _.map(ids, function(id) {
	            	var resolt = _.detect(self.cache, function(c) {return c.id === id;});
	            	if(resolt != undefined){
	                	return _.extend({}, resolt.values, {"id": id});
	                }
	                return _.extend({}, {"id": id});
	            });
	            if (self.debug_mode) {
	                if (_.include(records, undefined)) {
	                    throw "Record not correctly loaded";
	                }
	            }
	            var sort_fields = self._sort,
	                    compare = function (v1, v2) {
	                        return (v1 < v2) ? -1
	                             : (v1 > v2) ? 1
	                             : 0;
	                    };
	            records.sort(function (a, b) {
	                return _.reduce(sort_fields, function (acc, field) {
	                    if (acc) { return acc; }

	                    var sign = 1;
	                    if (field[0] === '-') {
	                        sign = -1;
	                        field = field.slice(1);
	                    }
	                    return sign * compare(a[field], b[field]);
	                }, 0);
	            });
	            completion.resolve(records);
	        };
	        if(to_get.length > 0) {
	            var rpc_promise = this._super(to_get, fields, options).then(function(records) {
	                _.each(records, function(record, index) {
	                    var id = to_get[index];
	                    var cached = _.detect(self.cache, function(x) {return x.id === id;});
	                    if (!cached) {
	                        self.cache.push({id: id, values: record});
	                    } else {
	                        // I assume cache value is prioritary
	                    	cached.values = _.defaults(_.clone(cached.values), record);
	                    }
	                });
	                return_records();
	            });
	            $.when(rpc_promise).fail(function() {completion.reject();});
	        } else {
	            return_records();
	        }
	        return completion.promise();
	    }
    });

    //- Liber - Arreglando bug de los datetime en español y utilizando formato con %p.
	if(_.isEmpty(Date.CultureInfo.amDesignator))
		Date.CultureInfo.amDesignator = 'AM';
	if(_.isEmpty(Date.CultureInfo.pmDesignator))
		Date.CultureInfo.pmDesignator = 'PM';
	//-END-

	dhtmlXChart.prototype.V = function (a, b) {
        if (this.e.origin != "auto" && this.e.origin < a) a = this.e.origin;
        var c, d, e;
        c = (b - a) / 8 || 1;
        var f = Math.floor(this.ga(c)),
            g = Math.pow(10, f),
            i = c / g;
        i = i > 5 ? 10 : 5;
        c = parseInt(i, 10) * g;
        if (c > Math.abs(a)) d = a < 0 ? -c : 0;
        else {
            var j = Math.abs(a),
                k = Math.floor(this.ga(j)),
                h = j / Math.pow(10, k);
            d = Math.ceil(h * 10) / 10 * Math.pow(10, k) - c;
            if (a < 0) d = -d - 2 * c
        }
        for (e = d; e < b;) {
            e += c;
            e = parseFloat((new Number(e)).toFixed(Math.abs(f)))
        }
        return {
            start: d,
            end: e,
            step: c<1?1: parseInt(c),
            fixNum: Math.abs(f)
        }
    };
}
