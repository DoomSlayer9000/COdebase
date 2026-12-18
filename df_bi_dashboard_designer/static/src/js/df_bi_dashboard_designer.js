openerp.df_bi_dashboard_designer = function (openerp) {
    var _t = openerp.web._t,
        _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;

    //Vars to indicate if key is pressed
    var ctrol_p = false;
    var shift_p = false;
    var alt_p = false;
    //Vars to define the dialogs default width
    var with_dialog = "50%";
    //List of menu ids
    var menu_ids = {};
    //Indicate if is (viewer/designer) page opened
    var current_page = false;
    //Global var to save dashboard_viewer data
    var dashboard_viewer = false;
    //Global var to get menu_id to open
    var menu_to_open = false;

    //Class to manage Back and Forward States saving dashboards data
    var Memento = openerp.web.Class.extend({
        //Class constructor
    	init: function(){
    		this.elements = [];
    		this.count = 0;
    	},
        //Get if can go back state
    	has_undo:function(){
    		return this.count > 0
    	},
        //Get if can go forward state
    	has_redo:function(){
    		return this.count < this.elements.length-1;
    	},
        //Get back dashboard data if can
    	redo: function(){
    		if (this.count < this.elements.length-1){
	    		return this.elements[++this.count];
	    	}
    	},
        //Get forward dashboard data if can
    	undo: function(){
    		if (this.count > 0){
	    		return this.elements[--this.count];
    		}
    	},
        //Push dashboard data in memento
    	push: function(element){
            if (this.has_redo())
            {
                values_to_delete =  this.elements.length - (this.count + 1);
                for(i = 0; i < values_to_delete; i++)
                    this.elements.pop();
            }
            this.count = this.elements.length;
    		this.elements[this.count] = element;
    	},

        //Set value for given key in all saved dashboard data
    	update_all_by_key: function(key, value){
    		if(this.count >= 0)
    			for (var i = 0; i < this.elements.length; i++)
					this.elements[i][key] = value;
    	},

        //Set value for given key in given element
    	update: function(element, key, value){
    		if(this.count >= 0){
    			this.elements[this.count] = element;
    			for (var i = 0; i < this.elements.length; i++)
    				if(i != this.count)
						this.elements[i][key] = value;
    		}
    	},

        //Clear memento data
    	clear: function(){
    		this.elements = [];
    		this.count = 0;
    	}
    });

    //Class to manage dashboard data
	var Dashboard =  openerp.web.Class.extend({
    	init:function(id, name, category, layout, board_1, board_2, board_3, board_4, filters, render){
    		//states new, saved, changed
    		this.state = 'new';
    		this.id = id ? this.id = id : 0;
    		this.id_save = 'dashboard_'+this.id;
    		this.name = name ? this.name = name : 'untitled';
    		this.layout = layout ? this.layout = layout : "layout_1";    		
    		this.category = category ? this.category = category : false;
    		this.board_1 = board_1 ? this.board_1 = board_1 : 0;
    		this.board_2 = board_2 ? this.board_2 = board_2 : 0;
    		this.board_3 = board_3 ? this.board_3 = board_3 : 0;
    		this.board_4 = board_4 ? this.board_4 = board_4 : 0;
            this.render = render ? render : true;
            this.filters = [];
            if(filters)this.load_filters_from_attr(filters);
    	},

        //Indicate that dashboard was changed and visual state change
        change_state:function(){
            if(this.state != 'new')  {
                this.state = 'changed';
                if(myDashboard.model)myDashboard.load_state();
            }
        },

        //Get Filter List from dashboard
        get_filters_data: function(){
            filter_list = [];
            for(i = 0; i < this.filters.length; i++)
                filter_list.push(this.filters[i].get_filter_data());
            return filter_list;
        },

        //Load filters data from filter_data_list
        load_filters_from_data: function(filter_data_list){
            this.filters = [];
            for(i = 0; i < filter_data_list.length; i++) {
                name = filter_data_list[i]['name'];
                numerical_id = filter_data_list[i]['numerical_id'];
                cube_name = filter_data_list[i]['cube_name'];
                schema_name = filter_data_list[i]['schema_name'];
                filter = new Filter(name, numerical_id, cube_name, schema_name);
                filter.boards = filter_data_list[i]['boards'];
                this.filters.push(filter);
            }
        },

        //Add filter for each board
        add_filters: function(filters, board_id, no_store){
            for (a = 0; a < filters.length; a++){
                flag = false;
                for(j = 0; j < this.filters.length; j++)
                    if(this.filters[j].name == filters[a].name){
                        this.filters[j].add_board(board_id);
                        flag = true;
                        break;
                     }
                if(!flag){
                    filters[a].add_board(board_id);
                    this.filters.push(filters[a]);
                }
            }
            if(!no_store)
                myDashboard.store_local('push');
            setTimeout("myDashboard.load_dashboard_filters();",300);
        },

        //Remove filter for each board
        remove_filters:function(board_id, no_store){
            new_list = [];
            for(k = 0; k < this.filters.length; k++)
                if(this.filters[k].remove_board(board_id))
                    new_list.push(this.filters[k]);
            this.filters = new_list;
            if(!no_store)
                myDashboard.store_local('push');
            setTimeout("myDashboard.load_dashboard_filters();",300);
        },

        //Remove filter given (id)
        remove_filters_by_id:function(id){
            new_list = [];
            for(i = 0; i < this.filters.length; i++){
                if(this.filters[i].name != id)
                    new_list.push(this.filters[i]);
            }

            this.filters = new_list;
            myDashboard.store_local('push');
            setTimeout("myDashboard.load_dashboard_filters();",300);
        },

        //Render widget with filters and save filters for dashboard
        render_widget: function(id, board_id, ids){
            widget = new openerp.df_bi_commons.Widget();
            my_ids = [];
            if(ids && ids != true)
                my_ids = ids;
            $deferred = widget.widget_render(id, my_ids);
            this_board = this;

            $deferred.done(function(result){
                if (board_id && current_page == 'designer'){
                    filters = [];
                    for(var i=0; i < result['columns'].length; i++)
                        filters.push(new Filter(result['columns'][i]['label'], result['columns'][i]['numerical_id'], result['cube_name'], result['schema_name']))
                    for(var i=0;i < result['rows'].length; i++)
                        filters.push(new Filter(result['rows'][i]['label'], result['rows'][i]['numerical_id'], result['cube_name'], result['schema_name']))
                    this_board.add_filters(filters, board_id);
                }
                else{
                    for (i = 0; i < this_board.filters.length; i++){
                        this_board.filters[i].cube_name = result['cube_name'];
                        this_board.filters[i].schema_name = result['schema_name'];
                    }
                }
                if(myDashboard && current_page == 'designer'){
                    myDashboard.disabled_enabled_change();
                    myDashboard.load_dashboard_filters();
                }
                else if(dashboard_viewer && current_page == 'viewer' && !ids)
                    dashboard_viewer.load_dashboard_filters();
            });
            return widget;
        },

        //Indicate if can save dashboard
        ready_to_save: function(){
            return this.has_widget();
        },

        //Indicate if dashboard has almost one widget
        has_widget: function(board){
            switch (board){
                case "board_1": return this.board_1 != 0;
                case "board_2": return this.board_2 != 0;
                case "board_3": return this.board_3 != 0;
                case "board_4": return this.board_4 != 0;
                default :  $("#board_2").append(this.board_1 != 0 + this.board_2 != 0 + this.board_3 != 0 + this.board_4 != 0);
                    return  this.board_1 != 0 || this.board_2 != 0 || this.board_3 != 0 || this.board_4 != 0;
            }
        },

        //Save dashboard in database
    	save: function(){
            if(this.ready_to_save()){
                mySelft = this;
                dashboards_attr = {}
                dashboards_attr['layout_type'] = this.layout;
                dashboards_attr['category'] = this.category;
                dashboards_attr['name'] = this.name;
                dashboards_attr['board_1'] = this.board_1;
                dashboards_attr['board_2'] = this.board_2;
                dashboards_attr['board_3'] = this.board_3;
                dashboards_attr['board_4'] = this.board_4;
                dashboards_attr['filters'] = this.filters;
                this.state = 'saved';
                return $.when(new openerp.web.Model(myDashboard.model).get_func("save")(this.id, dashboards_attr).pipe(function(result){
                    if(result){
                        mySelft.load_from_attr(result);
                    };
                })).then(myDashboard.load_state());
            }
    	},

        //Load data from database or memento
    	load_from_attr: function(dashboards_attr, memento_fn){
    		this.id = dashboards_attr['id'];  		
    		this.id_save = 'dashboard_'+this.id;
    		this.name = dashboards_attr['name'];  
    		this.category = dashboards_attr['category'];
    		this.layout = dashboards_attr['layout_type'];
    		this.state = dashboards_attr['state'];
    		this.board_1 = dashboards_attr['board_1'];
    		this.board_2 = dashboards_attr['board_2'];
    		this.board_3 = dashboards_attr['board_3'];
    		this.board_4 = dashboards_attr['board_4'];
            if(!memento_fn)
                this.load_filters_from_attr(dashboards_attr['filters']);
            else{
                this.load_filters_from_data(dashboards_attr['filters_data'])
            }

            this.render =  true;
    	},

        //Load filters for dashboard
        load_filters_from_attr: function(attrs){
            this.filters = [];
            for(i = 0; i < attrs.length; i++){
                this.filters.push(new Filter(attrs[i]['name'], attrs[i]['numerical_id'],attrs[i]['cube_name'],attrs[i]['schema_name'],attrs[i]['boards']));
            }
        },

        //Get dictionary with dashboard data to save in (database/memento)
        get_data:function(){
    		return {
    			'id':this.id,
    			'name' : this.name,
    			'layout_type' : this.layout,
    			'state' : this.state,
    			'category' : this.category,
    			'board_1' : this.board_1,
    			'board_2' : this.board_2,
    			'board_3' : this.board_3,
    			'board_4' : this.board_4,
                'filters' : this.filters,
                'filters_data' : this.get_filters_data(),
                'render' : this.render
    		}
    	},

/******************************		HTML 	*************************************/
        //Function to close Zoom view and render the dashboards widgets.
        close_zoom: function(){
            $("#board-zoom-screen").hide();
            $("#dashboard-container").show();
            $("#board-zoom").html('');
            $("#board-zoom").removeData();
            myDashboard.current_dashboard.render_widget(parseInt(widget_id)).appendTo($(".selected"));
        },

        //Function to Zoom view and render the dashboards widgets.
        zoom_board: function(){
            widget_id = myDashboard.current_dashboard.get_data()[$(".selected").attr('id')];
            if(widget_id){
                $("#board-zoom").html('');
                $("#board-zoom").removeData();
                $("#board-zoom-screen").show();
                $("#dashboard-container").hide(/*'slow'*/);
                $(".selected").html('');
                $(".selected").removeData();
                myDashboard.current_dashboard.render_widget(parseInt(widget_id)).appendTo($("#board-zoom"));
            }
        },

        //Load visual dashboards data for each board.
        load_boards_data: function(filters_ids){
            $('.widget-bar').draggable('enable');
            if (this.board_1 != 0){
                $('#board_1').html('');
                this.render_widget(this.board_1, false, filters_ids).appendTo($('#board_1'));
                $('#' + this.board_1).draggable('disable');
            }
            if (this.board_2 != 0){
                $('#board_2').html('');
                this.render_widget(this.board_2, false, filters_ids).appendTo($('#board_2'));
                $('#' + this.board_2).draggable('disable');
            }
            if (this.board_3 != 0){
                $('#board_3').html('');
                this.render_widget(this.board_3, false, filters_ids).appendTo($('#board_3'));
                $('#' + this.board_3).draggable('disable');
            }
            if (this.board_4 != 0){
                $('#board_4').html('');
                this.render_widget(this.board_4, false, filters_ids).appendTo($('#board_4'));
                $('#' + this.board_4).draggable('disable');
            }
        },

        //Load visual data for each board
        load_layout:function(){
            if(this.layout){
                var board_1 = $('#board_1');
                var board_2 = $('#board_2');
                var board_3 = $('#board_3');
                var board_4 = $('#board_4');
                board_1.removeClass('layout_1 layout_2 layout_4');
                board_2.removeClass('layout_1 layout_2 layout_4');
                board_3.removeClass('layout_1 layout_2 layout_4');
                board_4.removeClass('layout_1 layout_2 layout_4');
                board_2.css('float','left');
                board_2.show();
                board_3.show();
                board_4.show();
                switch (this.layout){
                    case "layout_1":
                        board_2.hide();
                        board_3.hide();
                        board_4.hide();
                        board_1.addClass('layout_1');
                        break;
                    case "layout_1-1":
                        board_3.hide();
                        board_4.hide();
                        board_1.addClass('layout_2');
                        board_2.addClass('layout_2');
                        break;
                    case "layout_1-2":
                        board_4.hide();
                        board_1.addClass('layout_2');
                        board_2.addClass('layout_4');
                        board_3.addClass('layout_4');
                        break;
                    case "layout_2-1":
                        board_4.hide();
                        board_1.addClass('layout_4');
                        board_2.addClass('layout_2');
                        board_3.addClass('layout_4');
                        board_2.css('float','right');
                        board_2.css('margin-right','2px');
                        break;
                    case "layout_2-2":
                        board_1.addClass('layout_4');
                        board_2.addClass('layout_4');
                        board_3.addClass('layout_4');
                        board_4.addClass('layout_4');
                        break;
                    board_1.addClass('layout_1');
                }
            }
        },

        //[Deprecated] Return html for dashboard tab
    	get_tab_html: function(selected){
			select = selected = true ? select = ' dashboards_tabs_selected' : '' 
			var tab_data = '<div id="' + this.id_save + '" class="dashboards_tabs' + selected + '">'+
								'<span>' +this.name +'</span>'+
								'<a href="#">x</a>'+
						   '</div>';			   
			return tab_data;
		},

        //Return default html with css for each board
		get_defaults_boards_html: function(){
			var boards = '<div name="board_1" id="board_1" class="board selected"></div> '+           	
		             '<div name="board_2" id="board_2" class="board"></div>'+
		             '<div name="board_3" id="board_3" class="board"></div>'+
		             '<div name="board_4" id="board_4" class="board"></div>';
			return boards;
		}
    });

    //Class to manage Filters data
    var Filter =  openerp.web.Class.extend({
        init: function(name, numerical_id, cube_name, schema_name, boards){
            this.name = name ? name : "";
            this.numerical_id = numerical_id ? numerical_id : 0;
            this.cube_name =  cube_name;
            this.schema_name = schema_name;
            this.boards = [];
            if (boards)this.load_boards_from_attr(boards);
        },

        //Set Filters for each board
        load_boards_from_attr: function(boards_attr){
            elements = boards_attr.replace('[', '').replace(']', '').split(', ');
            for(l = 0; l < elements.length; l++)
                this.boards.push(parseInt(elements[l]));
        },

        //Add board key if no has
        add_board: function(board_id){
            id = board_id
            if (isNaN(board_id))
                id = parseInt(board_id.split("_")[1]);
            flag = false;
            for(i = 0; i < this.boards.length; i++){
                if (this.boards[i] == id){
                    flag = true;
                    break;
                }
            }
            if (!flag)
                this.boards.push(id);
            return this.boards;
        },

        //Remove board key if exist
        remove_board: function(board_id){
            id = board_id
            if (isNaN(parseInt(board_id)))
                id = parseInt(board_id.split("_")[1]);
            var new_list = []
            for(h = 0; h < this.boards.length; h++)
                if (this.boards[h] != id)
                    new_list.push(this.boards[h]);
            this.boards = new_list;
            return this.boards.length > 0;
        },

        //Get dictionary with filter data to save in (database/memento)
        get_filter_data: function(){
            return{
                'name' : this.name,
                'numerical_id': this.numerical_id ,
                'cube_name': this.cube_name,
                'schema_name': this.schema_name,
                'boards': this.boards
            }
        }
    });

    //Class to do common
    var CommonPage = openerp.web.Class.extend({
        init: function(dashboard){
            common_p = this;
            this.model = 'df.bi.dashboard';
            this.current_dashboard = dashboard;
            $.when(new openerp.web.Model(this.model).get_func("get_menus_ids")().pipe(function(result){
                menu_ids = result;
            }));
        },

        //Open menu by (menu_id)
        open_menu: function(menu_id){
            var action =  { menu_id : menu_id };
            openerp.webclient.do_action(action);
        },

        //Set Filters palete css and data if no has filter
        check_filters_palete: function(){
            filter_palete = $('#dashboard-filters-area');
            if(filter_palete.children().size() > 0){
                $('#dashboard-filters-area p').remove();
                filter_palete.css('text-align', 'left')
            }
            else {
                filter_palete.append('<p>'+_lt('No filters')+'</p>');
                filter_palete.css('text-align', 'center')
            }
        },

        //Resize screen for zoom
        resize: function(zoom_in){
            body_height = parseInt($('body').css('height'));
            oe_header_height = $('#oe_header').css('display') != 'none' ? parseInt($('#oe_header').css('height')): 0;
            oe_menu_height = $('#oe_menu').css('display') != 'none' ? parseInt($('#oe_menu').css('height')): 0;
            oe_footer_height = $('#oe_footer').css('display') != 'none' ? parseInt($('#oe_footer').css('height')): 0;
            dasboard_right_header_height = $('#dashboard-right-header').css('display') != 'none' ? parseInt($('#dashboard-right-header').css('height')): 0;
            dasboard_filters_area_height = $('DIV#dashboard-filters-area').css('display') != 'none' ? parseInt($('DIV#dashboard-filters-area').css('height')): 0;
            if(zoom_in)
                edit_dashboard_height = body_height-oe_footer_height-dasboard_right_header_height-dasboard_filters_area_height - 21;
            else
                edit_dashboard_height = body_height-oe_header_height-oe_menu_height-oe_footer_height-dasboard_right_header_height-dasboard_filters_area_height + 8;
            $('#dashboard_edit_area').css('height', edit_dashboard_height);
        }
    });

    //Register Widget of dashboard designer page
    openerp.web.client_actions.add('df.bi.dashboard_interface.ui', 'openerp.df_bi_dashboard_designer.Widget');
    //Register Widget of dashboard viewer page
    openerp.web.client_actions.add('df.bi.dashboard_viewer.ui', 'openerp.df_bi_dashboard_designer.Widget_viewer');

    /*//[In develop] Invoke page
    openerp.df_bi_dashboard_designer.Invoker = openerp.web.View.extend({
        template: 'template_dashboard_viewer',
        folded: false,
        init: function(parent){
            this._super(parent);
            this.model = 'df.bi.dashboard';
        },
        start: function(){
            self = this;
            $.when(new openerp.web.Model(this.model).get_func("get_menu_to_open")().pipe(function(result){
                if(result) self.open_menu(result);
            }));
        },

        open_menu: function(menu_id){
            var action =  { menu_id : menu_id };
            openerp.webclient.do_action(action);
        }
    });*/
    
    //Dashboard Viewer Page
	openerp.df_bi_dashboard_designer.Widget_viewer = openerp.web.View.extend({    	
        template: 'template_dashboard_viewer',
        folded: false,

        //Init just first time the page setting
        init: function(parent){
        	this._super(parent);
            this.id = 'dashboard_viewer';
        	this.model = 'df.bi.dashboard';
            this.common_page = new CommonPage(this);
        },

        //This function is ejected whenever that page is invoked
		start: function(){
			dashboard_viewer = this;
            dashboard_viewer.filters_ids = [];
            dashboard_viewer.filters_in_use = 0;
            current_page = 'viewer';
            //this.menu_ids = this.get_menu_ids();
            $('DIV#dashboard-viewer').hide();
            this.setRigths();
			dashboard_viewer.current_dashboard = new Dashboard();
            var menu_id = parseInt($('.oe_secondary_submenu_item.leaf.active').attr('data-menu'))
                || parseInt($('a.oe_secondary_menu_item.leaf.active').attr('data-menu'));
                //|| parseInt($('a.active').attr('data-menu'));
            $.when(new openerp.web.Model(this.model + '.menu').get_func("get_menu_to_open")(menu_id).pipe(function(result){
                if(result){
                    menu_id = result;
                    dashboard_viewer.common_page.open_menu(menu_id);
                }
                else{
                    dashboard_viewer.load_dashboard_from_menu(menu_id);
                    dashboard_viewer.disabled_enabled_buttons();
                }
            })).then(dashboard_viewer.all_binds());
		},

        //Checking rigths to access
        setRigths : function()
        {
            modelrelated = 'df.bi.dashboard';
            this.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                if(!result)
                    $(".rigths").hide();
            });
        },

/********************* Filters ***********************/
        //Get name to show Filters view
        get_name_level: function(level,hierarchy,dimension, schema_name, cube_name, num_id) {
            var f_id = parseInt($('#'+num_id).attr('filter_id'),10);
            $.when(new openerp.web.Model("df.bi.level.filter").get_func("set_level")({},level,hierarchy,dimension)).pipe(function(result) {
                $.when(new openerp.web.Model("df.bi.level.filter").get_func("get_table")(f_id,schema_name,cube_name)).pipe(function(result) {
                    dashboard_viewer.call_filter_view(num_id,result[0],result[1]);
                });
            });
        },

        //Add visual filter and it css
        add_visual_filter : function (filter_id,node_id) {
            $('#'+node_id).css({"background-color" : "#FF0000"});
            $('#'+node_id).attr({"filter_id":filter_id,"red_class":"True"});
            this.filters_in_use = parseInt(this.filters_in_use,10) + 1;
            $('#filters_in_use').html(this.filters_in_use);
            this.add_or_refresh_tool_tip(filter_id, node_id);
        },

        //Add or refresh tooltip if exist for given Filter (filter_id)
        add_or_refresh_tool_tip : function (filter_id , node_id) {
            $.when(new openerp.web.Model("df.bi.level.filter").get_func("get_members")(filter_id)).pipe(function(result) {
                result[0] = result[0].toString().replace('Remove</a>', _lt('Remove')+'</a>');
                $('#'+node_id).qtip({
                    id: node_id,
                    /*content: {
                     text: 'You must have known to click me from the browser tooltip...!?'
                     },*/
                    show: {
                        event: 'mouseover'
                    },
                    /*hide: {
                     event: 'unfocus'
                     }*/
                    content: {
                        text: $(result[0]),
                        title: {
                            text: _lt(result[1]).toString()
                        }
                    },
                    hide: {
                        fixed: true,
                        delay: 300
                    },
                    style: {
                        classes: 'ui-tooltip-tipped ui-tooltip-rounded ui-tooltip-shadow' //ui-tooltip-light ui-tooltip-rounded ui-tooltip-shadow
                    },
                    events: {
                        render: function(event, api) {
                            $('#tip_remove_botton_'+filter_id).unbind('click');
                            $('#tip_remove_botton_'+filter_id).click(function(){
                                $.when(new openerp.web.Model("df.bi.level.filter").get_func("remove_filter")(filter_id)).pipe(function(result) {
                                    if(result){
                                        $('#'+node_id).attr("red_class","False")
                                        $('#'+node_id).css({"background-color" : "#3366CC"});
                                        $('#'+node_id).attr('filter_id','');
                                        dashboard_viewer.filters_in_use = parseInt(dashboard_viewer.filters_in_use,10) - 1;
                                        $('#filters_in_use').html(dashboard_viewer.filters_in_use);
                                        api.destroy();
                                        $('#'+node_id + ' div').removeClass('has_filter');
                                        $('#'+node_id + ' div').addClass('has_no_filter');
                                        list_ids = []
                                        for (i = 0; i < dashboard_viewer.filters_ids.length; i++)
                                        if (dashboard_viewer.filters_ids[i] != filter_id)
                                        list_ids.push(dashboard_viewer.filters_ids[i]);
                                        dashboard_viewer.filters_ids = list_ids;
                                        dashboard_viewer.current_dashboard.load_boards_data(dashboard_viewer.filters_ids);
                                    }
                                });
                            });
                        }
                    }
                });

            });

        },

        //Show Filter view in dialog
        call_filter_view : function (node_id,table,ids) {
            var aSelected = ids;
            var f_id = parseInt($('#'+node_id).attr('filter_id'),10);
            var action_manager = new openerp.web.ActionManager(this);
            $('#filter_area_top').html('');
            action_manager.appendTo($('#filter_area_top'));
            action_manager.do_action({
                res_model : 'df.bi.level.filter',
                res_id: f_id,
                views : [[false, 'form']],
                type : 'ir.actions.act_window',
                flags : {
                    search_view: false,
                    sidebar : false,
                    views_switcher : false,
                    action_buttons : false,
                    pager: false,
                    display_title : false
                }
            });
            var dialog = new openerp.web.Dialog(this, {
                title : _lt('Create Filter').toString(),
                width: 800,
                buttons : [
                    {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
                    {text: _t("Save"), click: function() {
                        var form_view = action_manager.inner_viewmanager.views.form.controller;
                        form_view.do_save(function() {
                            $.when(new openerp.web.Model("df.bi.level.filter").get_func("set_members")(form_view.get_selected_ids()[0],aSelected,form_view.get_fields_values().action)).pipe(function() {
                                //dashboard_viewer.add_visual_filter(form_view.get_selected_ids()[0],node_id);
                                if(isNaN(f_id)){
                                    dashboard_viewer.add_visual_filter(form_view.get_selected_ids()[0],node_id);
                                }
                                else{
                                    dashboard_viewer.add_or_refresh_tool_tip(form_view.get_selected_ids()[0],node_id);
                                }
                                founded = false;
                                for (i = 0; i < dashboard_viewer.filters_ids.length; i++)
                                    if (dashboard_viewer.filters_ids[i] == form_view.get_selected_ids()[0])
                                        founded = true;
                                if(!founded)
                                    dashboard_viewer.filters_ids.push(form_view.get_selected_ids()[0]);

                                $('#'+node_id + ' div').removeClass('has_no_filter');
                                $('#'+node_id + ' div').addClass('has_filter');
                                dashboard_viewer.current_dashboard.load_boards_data(dashboard_viewer.filters_ids);
                            });
                        }).then(function (){
                            dialog.close();
                        });
                    }}
                ]
            }).open();

            $('#filter_area').show().appendTo(dialog.$element);
            $('#filter_area_bottom').html('');
            $('#filter_area_bottom').append(table);
            $('#filter_table tr').click(function () {
                var id = this.id;
                var name = $(this).children().first().html();
                var object = {"id":id,"name":name};
                var index = -1;
                for(var i=0,j=aSelected.length; i<j; i++){
                    if(aSelected[i].id == id && aSelected[i].name == name){
                        index = i;
                        break;
                    }
                };
                if ( index === -1 ) {
                    aSelected.push( object );
                } else {
                    aSelected.splice( index, 1 );
                }
                $(this).toggleClass('row_selected');
            } );

            $('#filter_table').dataTable({
                "sScrollY": "275px",
                //"bPaginate": false,
                "bSort": false,
                "bScrollCollapse": true,
                "sPaginationType": "full_numbers",
                "oLanguage": {
                    "sLengthMenu": _t("Display _MENU_ records per page"),
                    "sZeroRecords": _t("Nothing found - sorry"),
                    "sInfo": _t("Showing _START_ to _END_ of _TOTAL_ records"),
                    "sInfoEmpty": _t("Showing 0 to 0 of 0 records"),
                    "sInfoFiltered": _t("(filtered from _MAX_ total records)"),
                    'sSearch': _t("Search"),
                    'oPaginate': {
                        'sFirst':    _t("First"),
                        'sPrevious': _t("Previous"),
                        'sNext':     _t("Next"),
                        'sLast':     _t("Last")
                    }
                }
            });

        },

 /********************* Binds ***********************/
        //Bind all elements with it function
        all_binds: function(){
             $(document).unbind('keydown');
             $(document).unbind('keyup');
             $(document).keydown(_.bind(this.all_key_down_binds, this));
             $(document).keyup(_.bind(this.all_key_up_binds, this));

             $('.level_filter').unbind('click');
             var thisis = this;
             $('.filters_icon').bind('click', function(e) {
                 if(e.target == this){
                     var $target = $(e.target);
                     var node_id = $target.parent().attr("id");
                     var num_id = $target.parent().attr("id");
                     var temp = String(num_id).split('_');
                     var level =  temp[temp.length -1];
                     var hierarchy = temp[temp.length -2];
                     var dimension = temp[temp.length -3];
                     var schema_name  =  $target.parent().attr('schema_name');
                     var cube_name  =  $target.parent().attr('cube_name');
                     thisis.get_name_level(level,hierarchy,dimension, schema_name, cube_name, num_id);
                     e.stopPropagation();
                 }
             });
         },

        //Enable or disable given element and it Hover Text
        disable_enable:function(sender, enabled, hover_text){
            if(enabled)	sender.removeClass('button_disabled').addClass('button_enabled');
            else sender.removeClass('button_enabled').addClass('button_disabled');
            sender.attr('title', hover_text);
            sender.unbind('click');
            if(enabled)sender.click(function(){dashboard_viewer.event_manager(this);});
        },

        //Manage (Disable/Enable) Buttons and it Hover Text
        disabled_enabled_buttons:function(){
            this.disable_enable($('#go_to_designer_button'), true, _lt('Edit dashboard').toString());
            this.disable_enable($('#go_to_manager_button'), true, _lt('Go to dashboard manager').toString());
            this.disable_enable($('#clear_cache_button'), true, _lt('Clear cache').toString());
        },

        //Bind each buttons with its functions
        event_manager : function (sender){
            switch($(sender).attr('id')){
                case 'go_to_designer_button' :
                    $.when(new openerp.web.Model(this.model).get_func("open_update")([dashboard_viewer.current_dashboard.id]).pipe(function(result){
                        if(result)
                            dashboard_viewer.common_page.open_menu(menu_ids['dashboard_designer_menu']);
                    })); break;
                case 'go_to_manager_button' :   dashboard_viewer.common_page.open_menu(menu_ids['dashboard_management_menu']); break;
                case 'clear_cache_button' :  $.when(new openerp.web.Model('df.bi.schema').get_func("clean_cache")().pipe(function(result){
                    if(result){
                        $("#dialog-confirm-cache").dialog({
                            resizable: false,
                            height:155,
                            width:250,
                            modal: true,
                            buttons: [
                                {text : _t("Acept"), click: function() {
                                    $(this).dialog('close');
                                    dashboard_viewer.current_dashboard.load_boards_data(dashboard_viewer.filters_ids);
                                }}
                            ]
                        });
                    }

                })); break
            }
        },

        //Bins all Key Down
        all_key_down_binds: function(e){
            //delete key
            if (e.keyCode == 46){
                return;
            }
            if(ctrol_p && e.keyCode == 90)
               return;
            if(ctrol_p && e.keyCode == 89)
               return;
            if(e.keyCode == 16)
                shift_p = true;
            if(e.keyCode == 17)
                ctrol_p = true;
            if(e.keyCode == 18)
                alt_p = true;
        },

        //Binds all Key Up
        all_key_up_binds: function(e){
            if(e.keyCode == 16)
                shift_p = false;
            if(e.keyCode == 17)
                ctrol_p = false;
            if(e.keyCode == 18)
                alt_p = false;
        },

/********************* Loads ***********************/
        //Load dashboard given menu_id
        load_dashboard_from_menu: function(menu_id){
            $.when(new openerp.web.Model(this.model + '.menu').get_func("get_dashboard_data")(menu_id).pipe(function(result){
                if(result){
                    id = result['id'];
                    name = result['name'];
                    category = result['category'];
                    layout = result['layout'];
                    board_1 = result['board_1'];
                    board_2 = result['board_2'];
                    board_3 = result['board_3'];
                    board_4 = result['board_4'];
                    filters = result['filters'];
                    dashboard_viewer.current_dashboard = new Dashboard(id, name, category, layout, board_1, board_2, board_3, board_4, filters);
                    $('DIV#dashboard_edit_area').append (dashboard_viewer.current_dashboard.get_defaults_boards_html());
                    $('#dashboard-name').append(name);
                    dashboard_viewer.current_dashboard.load_layout();
                    try{myDashboard;}
                    catch(error) {myDashboard = new openerp.df_bi_dashboard_designer.Widget();}

                    if(myDashboard && myDashboard.$element && myDashboard.$element.find("#zoom").attr('title') == _lt("Zoom Out").toString()) {
                        $("#oe_secondary_menu").show();
                        $("#oe_menu").show();
                        $("#oe_header").show();
                        myDashboard.common_page.resize();
                        $('#zoom').removeClass('fullscreen-out');
                        $('#zoom').addClass('fullscreen');
                        $('#zoom').attr('title', _lt('Zoom In'));
                        setTimeout("dashboard_viewer.current_dashboard.load_boards_data();", 600);
                    }
                    else {
                        dashboard_viewer.common_page.resize(false);
                        dashboard_viewer.current_dashboard.load_boards_data();
                    }

                    dashboard_viewer.load_events();
                    $('DIV#dashboard-viewer').show();
                }
                else
                {
                    var title = _lt('Dashboard Viewer');
                    var caption = _lt('Error in Dashboard Menu.')
                    var text_tr = _lt('Dashboard not found for this menu.</b>')
                    var question = _lt('Do you want to remove this menu?')
                    var img =  '<img id="question" src="/df_bi_dashboard_designer/static/src/img/error.png"/>'
                    var text = '<div id="text"><p><b id="note">' + caption +'<p><b id="note">' + text_tr + '<p></div>';
                    var div_quest = '<div id="question">'+question+'</div>';
                    var body = '<div class="dialog_question">' + img + text +'</div>' +  div_quest;

                    var dialog = new openerp.web.Dialog(this,{
                        title: title,
                        width: '35%',
                        buttons : [
                            //{text: _t("Ok"), click: function() { $(this).dialog('destroy'); }}
                            {text: _t("Yes"), click: function() {
                                $.when(new openerp.web.Model('df.bi.dashboard.menu').get_func("remove_menu")(menu_id).pipe(function(result1){
                                    if(result1){
                                        openerp.webclient.do_reload();
                                    }
                                }));
                                $(this).dialog('destroy');
                            }},
                            {text: _t("No"), click: function() { $(this).dialog('destroy'); }},
                            //{text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
                        ]
                    }).open();
                    dialog.$element.append(body);
                   //alert(_lt("Dashboard not found."));
                }
            }));
        },

        //Load dashboard filters (html/css/binds) from dashboard
        load_dashboard_filters: function(){
            filter_palete = $('#dashboard-filters-area');
            filter_palete.html('');
            for (i = 0; i < dashboard_viewer.current_dashboard.filters.length; i++) {
                filters_html = '<div schema_name="' + dashboard_viewer.current_dashboard.filters[i].schema_name + '" id = "'+
                    dashboard_viewer.current_dashboard.filters[i].numerical_id + '" ' +
                    'cube_name="' + dashboard_viewer.current_dashboard.filters[i].cube_name + '" class="dashboard-filter-container">' +
                    '<div id="filters_icon" class="filters_icon has_no_filter"></div>' +
                    '<span style="padding-right: 5px">' + dashboard_viewer.current_dashboard.filters[i].name + '</span>' +
                    ' </div>'
                filter_palete.append(filters_html);
            }
            dashboard_viewer.common_page.check_filters_palete();
            dashboard_viewer.all_binds();
        },

        //Bind events with actions
        load_events:function(){
			$('.board').unbind('click');    
			$('.board').click(function(ev,ui){			   	 
		   	 	 $('.selected').removeClass("selected");
		   	 	 $('#'+this.id).addClass("selected");			   	 
		   	});
        }
    });

/********************* Dashboard Designer Page ***********************/
    openerp.df_bi_dashboard_designer.Widget = openerp.web.View.extend({    	
        template: 'template_dashboard_designer',
        folded: false,
        
/********************* Init Page ***********************/
        //Init just first time the page setting
        init: function(parent) {
        	this._super(parent);
        	this.only_one = true;
        	this.model = 'df.bi.dashboard';
            this.common_page = new CommonPage(this);
        },

        //This function is ejected whenever that page is invoked
        start: function (){
            current_page = 'designer';
            with_dialog = parseInt($(".main_table").css("width"))/2 + "px";
            myDashboard = this;
            myDashboard.hide_in_start();
            myDashboard.memento = new Memento();
        	$('#dashboard_edit_area').html('');
            myDashboard.currentDashboard = null;
            myDashboard.load_widgets_data();
        	//No usar tabs
            myDashboard.counter = 1;
        	$('#dashboard-right-tabs').html('');
	     	$('#dashboard-right-tabs').hide();
            myDashboard.all_binds();
            myDashboard.only_one = false;
            myDashboard.open_dashboard(true);
            //openerp.webclient.set_title('Dashboard designer');
        },

        //All hide in start
        hide_in_start: function(){
            $("#dashboard-information").hide();
        },

/********************* Memento ***********************/
        //Manage all memento functions
        store_local: function(action, key, up_value){
            myDashboard = this;
            if (this.current_dashboard){
                data = this.current_dashboard.get_data();
                switch(action){
                    case 'clear': 	this.memento.clear(); myDashboard.disabled_enabled_buttons("on_memento");
                    case 'push': 	this.memento.push(myDashboard.current_dashboard.get_data()); break;
                    case 'save' : 	this.memento.update(data, 'state', 'changed');
                        this.memento.update_all_by_key('category', data['category']);
                        this.memento.update_all_by_key('name', data['name']);
                        this.memento.update_all_by_key('id', data['id']);break;
                    case 'update':  this.memento.update_all_by_key(key, up_value); break;
                }
            }
        },

        //Do redo to get next dashboard state
        redo : function(){
            myDashboard = this;
            res =  this.memento.redo();
            if(res){
                myDashboard.current_dashboard.load_from_attr(res, 'redo');
                setTimeout('myDashboard.loads_and_efect(false, false);',200);
            }
        },

        //Do undo to get preview dashboard state
        undo : function(){
            myDashboard = this;
            res =  this.memento.undo();
            data = this.current_dashboard.get_data();
            if(res){
                 this.current_dashboard.load_from_attr(res, 'undo');
                 setTimeout('myDashboard.loads_and_efect(false, false);',200);
            }
        },

/***************** Enable/Disable Buttons ******************/
        //Enable or disable given element and it Hover Text
        disable_enable:function(sender, enabled, hover_text){
        	if(enabled){sender.removeClass('button_disabled').addClass('button_enabled');}
        	else sender.removeClass('button_enabled').addClass('button_disabled');

        	sender.attr('title', hover_text);
        	sender.unbind('click');
        	if(enabled)sender.click(function(){myDashboard.event_manager(this);});
        },

        //Get hover text given text or not
        get_hover_text:function(text){
            if(!this.current_dashboard)
                return _lt('No dashboard');
            return this.current_dashboard.ready_to_save() ? _lt(text): _lt('No widget in dashboard');
        },

        //Manage (Disable/Enable) Buttons and it Hover Text only one
        disabled_enabled_one: function(){
            myDashboard = this;
            this.disable_enable($('#close_zoom'), true, _lt('Close'));
            this.disable_enable($('#help'), true, _lt('Help'));
            this.disable_enable($('#new_dashboard_button'), true, _lt('New'));
            //Change layout
            enabled_button = this.current_dashboard;
            sender = $('#change_layout_dashboard_button');
            hover_text = enabled_button ? hover_text = _lt('Change Layout') : _lt('No dashboard');
            this.disable_enable(sender, enabled_button, hover_text);
            //open
            $.when(new openerp.web.Model(this.model).get_func("exist_dashboard")().pipe(function(enabled_button){
                sender = $('#open_dashboard_button');
                hover_text = enabled_button ? hover_text = _lt('Open') : _lt('No dashboard to open');
                myDashboard.disable_enable(sender, enabled_button, hover_text);
            }));
        },

        //Manage (Disable/Enable) Buttons and it Hover Text Zoom
        disabled_enabled_zoom: function(){
            sender = $('#zoom_board');
            enabled_button = this.current_dashboard && this.current_dashboard.has_widget($(".selected").attr('id')) > 0;
            hover_text = enabled_button ? hover_text = _lt('Zoom selected widget') : this.get_hover_text('No widget selected');
            this.disable_enable(sender, enabled_button, hover_text);
        },

        //Manage (Disable/Enable) Buttons and it Hover Text Save Buttons
        disabled_enabled_save: function(){
            this.disabled_enabled_zoom();
            this.disabled_enabled_stored();
            //save
            enabled_button = this.current_dashboard.ready_to_save() && this.current_dashboard.state != 'saved';
            sender = $('#save_dashboard_button');
            hover_text = enabled_button ? hover_text = _lt('Save') : this.get_hover_text('No dashboard to save');
            if (this.current_dashboard && this.current_dashboard.state != 'new'){
                if(this.current_dashboard.state == 'saved') hover_text = _lt('Changes saved');
                else hover_text = _lt('Save changes');
            }
            this.disable_enable(sender, enabled_button, hover_text);
            //Save As
            enabled_button = this.current_dashboard.ready_to_save();
            sender = $('#save_as_dashboard_button');
            hover_text = enabled_button ? hover_text = _lt('Save as') : this.get_hover_text('No dashboard to save as');
            this.disable_enable(sender, enabled_button, hover_text)
        },

        //Manage (Disable/Enable) Buttons and it Hover Text on widgets
        disabled_enabled_on_widget: function(){
            this.disabled_enabled_save();
            this.disabled_enabled_change();
        },

        //Manage (Disable/Enable) Buttons and it Hover Text if dashboard change
        disabled_enabled_change: function(){
            this.disable_enable($('#redo_dashboard_button'), this.memento.has_redo(), _lt('Redo (ctrol+y)'));
            this.disable_enable($('#undo_dashboard_button'), this.memento.has_undo(), _lt('Undo (ctrol+z)'));
        },

        //Manage (Disable/Enable) Buttons and it Hover Text if dashboard is stored
        disabled_enabled_stored: function(){
            myDashboard = this;
            //export to menu
            enabled_button = myDashboard.current_dashboard.ready_to_save() && myDashboard.current_dashboard.state != 'new';
            sender = $('#export_menu_button');
            hover_text = enabled_button ? hover_text = _lt('Export to menu') : myDashboard.get_hover_text('Requiered to save dashboard first');
            myDashboard.disable_enable(sender, enabled_button, hover_text);
            //show menu
            if(myDashboard.current_dashboard.ready_to_save()) {
                $.when(new openerp.web.Model(myDashboard.model).get_func("has_menu")(myDashboard.current_dashboard.id).pipe(function(enabled_button){
                    sender = $('#show_menu_button');
                    hover_text = enabled_button ? hover_text = _lt('Show menu list') : myDashboard.get_hover_text('No menu');
                    myDashboard.disable_enable(sender, enabled_button, hover_text);
                }));
            }
            else{
                sender = $('#show_menu_button');
                hover_text = myDashboard.get_hover_text('No menu');
                myDashboard.disable_enable(sender, false, hover_text);
            }
            //Edit
            enabled_button = myDashboard.current_dashboard.ready_to_save() && myDashboard.current_dashboard.state != 'new';
            sender = $('#edit_dashboard_button');
            hover_text = enabled_button ? hover_text = _lt('Edit') :  myDashboard.get_hover_text('Requiered to save dashboard to edit');
            myDashboard.disable_enable(sender, enabled_button, hover_text);
        },

        //Invoke all Manage (Disable/Enable) Buttons and it Hover Text
        disabled_enabled_buttons:function(event){
            this.disabled_enabled_one();
            this.disabled_enabled_zoom();
            this.disabled_enabled_on_widget();
            this.disabled_enabled_change();
            this.disabled_enabled_stored();
        },

        //Applying CSS
		load_css: function(sender){
			/*Tabs*/
			tab1 = $('#dashboard-right-tabs div:first-child');
			if(tab1)
	   			tab1.css('border','1px solid #000');
			/*height = $('#dashboard-right-content').css('height');
			$('#dashboard-right-content').css('height', height);	
			right_content_height = parseInt(height.substring(0,height.length-2));
			height = $('.dashboard-filter-container').css('height');
			dasboard_filter_height = parseInt(height.substring(0,height.length-2));			
			$('#dashboard_edit_area').css('height', right_content_height - dasboard_filter_height);*/

            /*$(sender).hover(function(){
                $(this).fadeTo("slow", 1.0); // Cambia la opacidad al 100 %
            },function(){
                $(this).fadeTo("slow", 0.7); // Cambia la opacidad al 50%
            });*/
		},

        //All page binds
        all_binds: function(){
            myDashboard = this;
//********************* unbinding al events************************************		
	     	  $('.dashboard-filter-container a').unbind('click');	
	     	  $('.dashboards_tabs').unbind('click');
	     	  $('.dashboards_tabs a').unbind('click');
//********************* binding al events*********************************** 			  
		  	  $('.dashboard-filter-container a').click(function() {myDashboard.close_filter(this);});
		  	  $('.dashboards_tabs').click(function(){ myDashboard.change_dashboard(this); });
		  	  $('.dashboards_tabs a').click(function(){ myDashboard.close_dashboard(this); });
//********************* Events that executes only one *********************************** 		  	  
		  	  if(myDashboard.only_one){
		     	  $("#zoom").toggle(this.zoomIn,this.zoomOut);
		     	  $(document).unbind('keydown');
		     	  $(document).unbind('keyup');
		     	  $(document).keydown(_.bind(this.all_key_down_binds, this));		     	  
			  	  $(document).keyup(_.bind(this.all_key_up_binds, this));
	     	  }	
        },

        //Bind each buttons with its functions
        event_manager : function (sender){
            myDashboard = this;
          switch($(sender).attr('id')){
              case 'new_dashboard_button' : if(!myDashboard.current_dashboard || myDashboard.current_dashboard.state == 'saved')
                  myDashboard.create_new_dashboard(); else myDashboard.question_dialog('new'); break;
              case 'open_dashboard_button' : if(!myDashboard.current_dashboard || myDashboard.current_dashboard.state == 'saved')
                  myDashboard.open_dialog(); else myDashboard.question_dialog('open'); break;
              case 'edit_dashboard_button': if($(sender).hasClass('button_enabled'))
                  myDashboard.save_as_dashboard(myDashboard.current_dashboard.id, 'Edit dashboard data', 'edit');break;
              case 'change_layout_dashboard_button': myDashboard.change_layout();break;
              case 'save_dashboard_button': myDashboard.save_dashboard();break;
              case 'save_as_dashboard_button': myDashboard.save_as_dashboard(false, 'Save dashboard as', 'save_as');break;
              case 'export_menu_button' : if(myDashboard.current_dashboard && myDashboard.current_dashboard.state == 'changed')
                  myDashboard.question_dialog('export');	else myDashboard.export_to_menu(); break;
              case 'zoom_board' : myDashboard.current_dashboard.zoom_board(); break;

              case 'redo_dashboard_button': myDashboard.redo(); break;
              case 'undo_dashboard_button': myDashboard.undo(); break;
              case 'show_menu_button': myDashboard.show_menu(); break;
              case 'close_zoom': myDashboard.current_dashboard.close_zoom(); break;
            }
        },

        //Remove selected widget in (database/html/css)
        remove_selcted_widget: function(){
            myDashboard = this;
            var current_element = $(".selected");
            current_element.children().size();
            if(current_element.children().size() == 0) return;
            if(current_element.attr("id")){
                myDashboard.current_dashboard.change_state();
                var id = false;
                switch(current_element.attr("id")){
                    case 'board_1': id = myDashboard.current_dashboard.board_1;
                        myDashboard.current_dashboard.board_1 = 0; break;
                    case 'board_2': id = myDashboard.current_dashboard.board_2;
                        myDashboard.current_dashboard.board_2 = 0; break;
                    case 'board_3': id = myDashboard.current_dashboard.board_3;
                        myDashboard.current_dashboard.board_3 = 0; break;
                    case 'board_4': id = myDashboard.current_dashboard.board_4;
                        myDashboard.current_dashboard.board_4 = 0; break;
                }
                myDashboard.current_dashboard.remove_filters(current_element.attr("id"));
                myDashboard.disabled_enabled_save();
                myDashboard.disabled_enabled_zoom();
                //without efect
                current_element.children().hide();
                current_element.children().remove();
                $("#" + id).draggable('enable');
                /* Efecto de Eliminar
                current_element.children().hide(1000, function () {
                    current_element.children().remove();
                    $("#" + id).draggable('enable');
                });*/

            }
        },

        //Binds all Key Down
		all_key_down_binds: function(e){
            myDashboard = this;
	    	//delete key
            if ((e.keyCode == 17 || e.keyCode == 27) && $("#dashboard-container").css('display') == 'none'){
                myDashboard.current_dashboard.close_zoom();
                return false;
            }
		    if (e.keyCode == 46){
                if($(':focus').html() == null)
                    myDashboard.remove_selcted_widget();
            }
            if(ctrol_p && e.keyCode == 90)
                myDashboard.undo();
            if(ctrol_p && e.keyCode == 89)
                myDashboard.redo();
            if(e.keyCode == 16)
            	shift_p = true;
            if(e.keyCode == 17)
            	ctrol_p = true;
            if(e.keyCode == 18)
            	alt_p = true; 
            /*if(e.keyCode == 83 && ctrol_p)
             myDashboard.save_dashboard();
            if (e.ctrlKey)
			     e.keyCode = 505; 
			if(e.keyCode == 505){
			    return false;   
			} */
	    },

        //Binds all Key Up
	    all_key_up_binds: function(e){
            myDashboard = this;
	    	if(e.keyCode == 16)
            	shift_p = false;
            if(e.keyCode == 17)
            	ctrol_p = false;
            if(e.keyCode == 18)
            	alt_p = false; 
	    },

/*********************** Zoom **************************/
        //Zoom In page and render all boards widgets
        zoomIn:function(){
            $(".openerp .menu").hide();
            $('.board').html('');
            $('#oe_secondary_menu').hide();
            myDashboard.truncate_name_by_size();
            $("#oe_menu").hide();
            $("#oe_header").hide();
            $('#zoom').removeClass('fullscreen');
            $('#zoom').addClass('fullscreen-out');
            $('#zoom').attr('title', _lt('Zoom Out'));
            myDashboard.common_page.resize(true);
            setTimeout("myDashboard.current_dashboard.load_boards_data();", 600);
        },

        //Zoom Out page and render all boards widgets
        zoomOut:function(){
            $(".openerp .menu").show();
            $('.board').html('');
            $("#oe_secondary_menu").show();
            myDashboard.truncate_name_by_size();
            $("#oe_menu").show();
            $("#oe_header").show();
            myDashboard.common_page.resize();
            $('#zoom').removeClass('fullscreen-out');
            $('#zoom').addClass('fullscreen');
            $('#zoom').attr('title', _lt('Zoom In'));
            setTimeout("myDashboard.current_dashboard.load_boards_data();", 600);
        },

/********************* Aux Functions ***********************/
        //Truncate widget name if it overflow Ex:(ExampleTruncate1 -> Example...)
        truncate_name_by_size: function(){
            myDashboard = this;
            width_p = 0;
            $(".widget-bar li p").each(function(){
                if (parseInt($(this).css("width")) != 0){
                    width_p = parseInt($(this).css("width"));
                }
            });
            $(".widget-bar li p").each(function(){
                test_span = document.createElement('span');
                test_span.id = 'span_width'
                test_span.innerHTML = this.name;
                $('#truncate_text').append(test_span);

                text_width = parseInt($(test_span).css("width"));

                if(text_width < width_p)
                    this.innerHTML = this.name;
                else{
                    for(i = 5; i < this.name.length; i++){
                        trunk_text =  this.name.substring(0,i) + "...";
                        test_span.innerHTML = trunk_text
                        $('#truncate_text').append(test_span);
                        text_width = parseInt($(test_span).css("width"));
                        if(text_width > width_p){
                            this.innerHTML = trunk_text; break;
                        }
                    }
                }
                $('#span_width').remove();
            });
        },

/************************* Filters ***************************/
        //Close filter to dashboard no use it
        close_filter: function(sender){
            myDashboard = this;
            filter_palete = $('#dashboard-filters-area');
            filter_id = $("#" + $(sender).parent().attr('id') + " span").html();
            myDashboard.current_dashboard.remove_filters_by_id(filter_id);
            $(sender).parent().remove();
            myDashboard.common_page.check_filters_palete();
            myDashboard.current_dashboard.change_state();
            myDashboard.disabled_enabled_change();
        },

/********************** Loads Functions **********************/
        //Load dashboard state (html, css, enable/disable buttons)
        load_state: function(){
            myDashboard = this;
            $('#dashboard-information ul li.oe-arrow-list-selected').removeClass('oe-arrow-list-selected');
            switch(myDashboard.current_dashboard.state){
                case 'new' : $('#new').addClass('oe-arrow-list-selected');break;
                case 'saved': $('#saved').addClass('oe-arrow-list-selected');break;
                case 'changed' : $('#unsaved').addClass('oe-arrow-list-selected');break;
            }
            myDashboard.current_dashboard ? $('#dashboard-information').show() : $('#dashboard-information').hide();
            myDashboard.disabled_enabled_buttons();
        },

        //Load all events
	    load_events:function(){
            myDashboard = this;
			//Widgets Events
        	icons = {
				header: "ui-icon-circle-triangle-e",
				headerSelected: "ui-icon-circle-triangle-s"
			};
			stop = false;

			$("#accordion h2").unbind('click');
			$("#accordion h2").click(function(event) {
				if (stop) {
					event.stopImmediatePropagation();
					event.preventDefault();
					stop = false;
				}

			});
        	$('#dashboard-left-content').accordion({
    			header:'h2',
    			icons:icons,
    			show: '2',
    			display: '2',
    			collapsible: true,
        	}).sortable({
	        		cancel: '.ui-accordion-content-active',
					axis: "y",
					handle: "h2",
					stop: function(event, ui) {
						stop = true;
					},
					containment:'parent'
                });
			$('.ui-accordion-content').css('overflow','visible').css('background','none').css('border','none').css('height','auto').css('width','auto');

			$('.board').unbind('click');
			$('.board').click(function(ev,ui){
		   	 	 $('.selected').removeClass("selected");
		   	 	 $('#'+this.id).addClass("selected");
                 myDashboard.disabled_enabled_zoom();
		   	});

            $('.board').unbind('dblclick');
            $('.board').dblclick(function(ev,ui){
                //myDashboard.current_dashboard.zoom_board();
            });
            $('#board-zoom').unbind('dblclick');
            $('#board-zoom').dblclick(function(ev,ui){
                myDashboard.current_dashboard.close_zoom();
            });

            $('.widget_cloneimg').unbind('draggable');
        	$('.widget_cloneimg').draggable({
	            //containment: 'parent',
	            accept: '.widget_cloneimg',
	        });

        	//Widgets
			widgets = $('.widget-bar');
		   	widgets.unbind('draggable');
	       	widgets.draggable({
	       		helper:"clone",
	       		start:function(event, ui){
	       			var clone = $(ui.helper);
	       			clone.css('width',$(this).css('width'));
	       			clone.css('height',$(this).css('height'));
	       		}
            });

	       $('.board').unbind('droppable');
	       $('.board').droppable({
		      accept: '.widget-bar',
		      /*activeClass: 'widget_box',*/
		      hoverClass: 'selected',
		      tolerance: 'fit',
		      drop: function(ev, ui) {
		      	  var id = ui.draggable.attr("id");
		      	  ui.draggable.draggable('disable');
                  old_widget_id = '#'+ myDashboard.current_dashboard.get_data()[this.id];
		      	  if($(this).children().size() > 0) {
                        child = $(this).children();
                        child.hide(1000, function (){
                            child.remove();
                            $(old_widget_id).draggable('enable');
                        });
                  }
                  myDashboard.current_dashboard.render_widget(parseInt(id), this.id, true).appendTo($(this));
                  switch(this.id){
                      case 'board_1': myDashboard.current_dashboard.board_1 = parseInt(id);break;
                      case 'board_2': myDashboard.current_dashboard.board_2 = parseInt(id);break;
                      case 'board_3': myDashboard.current_dashboard.board_3 = parseInt(id);break;
                      case 'board_4': myDashboard.current_dashboard.board_4 = parseInt(id);break;
                  }
                  $(".selected").removeClass('selected');
				  $(this).addClass('selected');
                  myDashboard.current_dashboard.change_state();
                  myDashboard.disabled_enabled_on_widget();
              }
	       });
	       return true;
        },

        //Load widget data (html, css, icons and bind events)
        load_widgets_data: function(){
            myDashboard = this;
    		return $.when(new openerp.web.Model('df.bi.widget').get_func("get_widgets_data")().pipe(function(result){
    			var widget_palete = $('#dashboard-left-content');
                widget_palete.removeData();
                for (category in result){
                    h2_category = document.createElement('h2');
                    h2_category.innerHTML = category;
                    html_result = document.createElement('div');
                    html_result.id = "dashboard-input-div";
                    ul = document.createElement('ul');
                    for(i = 0; i < result[category].length; i++){
                        id = result[category][i][0];
                        name = result[category][i][1];
                        type = result[category][i][2];
                        desc = result[category][i][3];
                        html_widget = document.createElement('div');
                        html_widget.id = id;
                        html_widget.name = name;
                        html_widget.className = "widget-bar draghandle";

                        li_img = document.createElement('li');
                        widget_img = document.createElement('img');
                        widget_img.id = "widget-img";
                        widget_img.src = "/df_bi_dashboard_designer/static/src/img/icon.png";
                        switch(type){
                            case "table": widget_img.src = "/df_bi_dashboard_designer/static/src/img/table.png"; break;
                            case "pie": widget_img.src = "/df_bi_dashboard_designer/static/src/img/pie.png"; break;
                            case "bar": widget_img.src = "/df_bi_dashboard_designer/static/src/img/bar.png"; break;
                            case "line": widget_img.src = "/df_bi_dashboard_designer/static/src/img/line_chart.png"; break;
                        }
                        li_img.appendChild(widget_img);
                        html_widget.appendChild(li_img);

                        li_name = document.createElement('li');
                        p_name = document.createElement('p');
                        p_name.id = id;
                        p_name.style.marginTop = '5px';
                        p_name.innerHTML = _lt('Name: ');
                        p_name.name = p_name.innerHTML + name;
                        li_name.appendChild(p_name);
                        html_widget.appendChild(li_name);

                        li_type = document.createElement('li');
                        p_type = document.createElement('p')
                        p_type.innerHTML = _lt('Type: ');
                        p_type.name = _lt('Type: ') + _t(type);
                        li_type.appendChild(p_type);
                        html_widget.appendChild(li_type);

                        description = _lt("No description");
                        if(desc)
                            description = _lt("Description: ") + desc;
                        html_widget.title = _lt("Name: ") + name + "\n" + _lt("Type: ") + _t(type) + "\n" + description
                        ul.appendChild(html_widget);
                        html_result.appendChild(h2_category);
                        html_result.appendChild(ul);
                        widget_palete.append(html_result);
                    }
                }
                myDashboard.truncate_name_by_size();
                return myDashboard.load_events();
			}));
        },

        //Load dashboard filters (html/css/binds) from dashboard
		load_dashboard_filters: function(){
            myDashboard = this;
            filter_palete = $('#dashboard-filters-area');
            filter_palete.html('');
            for (i = 0; i < myDashboard.current_dashboard.filters.length; i++) {
                filters_html = '<div id="' + myDashboard.current_dashboard.filters[i].name + '" class="dashboard-filter-container">' +
                    '<div id="filters_icon" class="filters_icon has_filter"></div>' +
                    '<span>' + myDashboard.current_dashboard.filters[i].name + '</span>' +
                    '<a title="'+ _lt("Close").toString()+'" href="#">x</a>' +
                    ' </div>'
                filter_palete.append(filters_html);
            }
            myDashboard.common_page.check_filters_palete();
            myDashboard.all_binds();
		},

        //Render widget and load visual efects
        loads_and_efect: function(efect, info_efect){
              myDashboard = this;
              $('.dashboards_tabs_selected').removeClass('dashboards_tabs_selected');
              $('#dashboard-right-tabs').append(myDashboard.current_dashboard.get_tab_html(true));
              if (efect){
                  if(info_efect)
                      $('#dashboard-information').hide();
                  $('#dashboard_edit_area').hide();
              }
              if(myDashboard.current_dashboard.render){
                  $('#dashboard_edit_area').html(myDashboard.current_dashboard.get_defaults_boards_html());
                  myDashboard.current_dashboard.load_boards_data();
              }
              /*for(board in myDashboard.current_dashboard.filters_boards)
                  if($("#" + board).children().size() == 0) {
                         myDashboard.current_dashboard.remove_filters(board);
                  } */

                myDashboard.disabled_enabled_buttons("on_load");
                myDashboard.disabled_enabled_buttons("on_start");
                myDashboard.current_dashboard.load_layout();
                myDashboard.load_state();
              setTimeout("myDashboard.load_dashboard_filters();",300);
              myDashboard.load_events();
              if(myDashboard.current_dashboard)  $('#dashboard_edit_area').show();
        },

/*********************** Menus *************************/
        //Export dashboard to menu for dashboard show it with dashboard_viewer
        export_to_menu: function(){
            myDashboard = this;
            if (myDashboard.current_dashboard.state != 'new' && myDashboard.current_dashboard) {
                var action_manager = new openerp.web.ActionManager(this);
                action_manager.do_action({
                    res_model:myDashboard.model + '.menu',
                    res_id:myDashboard.process_id,
                    views:[
                        [false, 'form']
                    ],
                    type:'ir.actions.act_window',
                    target:'new',
                    context:{'dashboard_id':myDashboard.current_dashboard.id},
                    flags:{
                        search_view:false,
                        sidebar:false,
                        views_switcher:false,
                        action_buttons:false,
                        pager:false
                    }
                }, function () {
                    myDashboard.refresh_menu();
                    myDashboard.disabled_enabled_buttons("on_load");
                });
                action_manager.dialog.stop();
                attrs = {'width':with_dialog, 'title':(_lt('Export to menu')).toString()}
                action_manager.dialog.open(attrs);
            }
        },

        //Refresh all html css and js in current page
        refresh_menu:function(){
            myDashboard = this;
            $.when(new openerp.web.Model(myDashboard.model).get_func("refresh_page")().pipe(function(result){
                if(result) {
                    openerp.webclient.do_reload();
                }
                //this.$secondary_menu.addClass(this.folded ? 'oe_folded' : 'oe_unfolded');
            }));
        },

        //Dialog to export menu
        show_menu: function(){
            myDashboard = this;
            title_tr = (_lt('Menu list')).toString();
            model = myDashboard.model + '.menu';
            var action_manager = new openerp.web.ActionManager(this);
            action_manager.do_action({
                name: title_tr,
                res_model : model,
                res_id: myDashboard.process_id,
                views : [[false, 'list']],
                type : 'ir.actions.act_window',
                context : {'task' : 'open', 'xml': false},
                view_mode : 'tree',
                domain : [['dashboard_id','=',myDashboard.current_dashboard.id]],
                target:'new',
                flags : {
                    search_view: true,
                    sidebar : true,
                    views_switcher : false,
                    action_buttons : true,
                    pager: true
                }
            },function(){
                return $.when(new openerp.web.Model(myDashboard.model + '.menu').get_func("get_menu_to_open")().pipe(function(result){
                    if(result){
                        if(myDashboard.current_dashboard.state == 'saved')
                            myDashboard.common_page.open_menu(result);
                        else
                            myDashboard.question_dialog('open_menu', result);
                    }
                    else
                        $.when(new openerp.web.Model(myDashboard.model).get_func("has_menu")(myDashboard.current_dashboard.id).pipe(function(result){
                            if(!result){
                                myDashboard.refresh_menu();
                                myDashboard.disabled_enabled_buttons("on_has_menu");
                            }
                        }));
                }));
            });
            //action_manager.dialog.stop();
            attrs = {'width':'70%', 'title' : title_tr}
            action_manager.dialog.open(attrs);
        },

/********************* Dashboards ***********************/
        //Change current layout to display widgets
        change_layout: function(){
            myDashboard = this;
            if(myDashboard.current_dashboard){
                var dialog = new openerp.web.Dialog(this,{
                    width: 490,
                    height: 160,
                    title:_lt('Change layout'),
                    close:_.bind(myDashboard.current_dashboard.load_layout, this)
                }).open();
                var layouts = '<div class="layouts"><img title="Layout 1" id="layout_1" src="/df_bi_dashboard_designer/static/src/img/layout_1.png" align="left" valign="middle"/>'+
                    '<img title="Layout 1-1" id="layout_1-1" src="/df_bi_dashboard_designer/static/src/img/layout_1-1.png" align="left" valign="middle"/>'+
                    '<img title="Layout 1-2" id="layout_1-2" src="/df_bi_dashboard_designer/static/src/img/layout_1-2.png" align="left" valign="middle"/>'+
                    '<img title="Layout 2-1" id="layout_2-1" src="/df_bi_dashboard_designer/static/src/img/layout_2-1.png" align="left" valign="middle"/>'+
                    '<img title="Layout 2-2" id="layout_2-2" src="/df_bi_dashboard_designer/static/src/img/layout_2-2.png" align="left" valign="middle" margin="20"/></div>'
                var text = '<p><strong>' + _lt('Choose dashboard layout') + '</strong></p>';
                var content = '<div id="layouts">'+text+layouts+'</div>';

                dialog.$element.append(content);
                dialog.$element.find('.selected_layout').removeClass("selected_layout");
                dialog.$element.find('#'+myDashboard.current_dashboard.layout).addClass("selected_layout");

                $("#layouts img").click(function(){
                    if(this.id != myDashboard.current_dashboard.layout){
                        myDashboard.current_dashboard.layout = this.id;
                        myDashboard.current_dashboard.change_state();
                        myDashboard.current_dashboard.render = true;
                        myDashboard.store_local('push');
                        myDashboard.loads_and_efect(true, false);
                    }
                    dialog.close();
                });
            }
        },

        //[Deprecated] Change dashboard by current tab selected
        change_dashboard:function(sender){
            myDashboard = this;
            $('.dashboards_tabs_selected').removeClass('dashboards_tabs_selected');
            $(sender).addClass('dashboards_tabs_selected');
        },

        //[Deprecated] Close current Dashboard
        close_dashboard: function(sender){
            myDashboard = this;
            selected = $(sender).parent().hasClass('dashboards_tabs_selected');
            $(sender).parent().remove();
            if(selected){
                tab1 = $('#dashboard-right-tabs div:first-child');
                if(tab1)
                    tab1.addClass('dashboards_tabs_selected');
            }
            myDashboard.load_css();
        },

        //Create New dashboard function and set (htlm css, js)
		create_new_dashboard: function(){
            myDashboard = this;
            myDashboard.current_dashboard = new Dashboard();
            myDashboard.common_page.resize();
            myDashboard.store_local('clear');
	   		$('.widget-bar').draggable('enable');
            myDashboard.loads_and_efect(true, true);
		},

        //(Save/Save as) dashboard and do action
        save_dashboard: function(action, id){
            myDashboard = this;
            if(myDashboard.current_dashboard)
                if(myDashboard.current_dashboard.state != 'new'){
                    myDashboard.current_dashboard.save();
                    myDashboard.store_local('save');
                    myDashboard.do_event(action, id);
                }
                else{
                    this.save_as_dashboard('write', 'Save dashboard', action);
                }
        },

        //Save As dashboard and do action
		save_as_dashboard: function(id, title, task){
            myDashboard = this;
			if(myDashboard.current_dashboard){
				var cont = 0;
		        var action_manager = new openerp.web.ActionManager(this);
		        current_id = myDashboard.process_id;
		        do_task = task || 'save';
		        if (task == 'save_open')
		        	do_task = 'save';
		        if(id && id > 0) current_id = id;

		        action_manager.do_action({
		            res_model : myDashboard.model,
		            res_id: current_id,
                    //view_id: menu_ids['dashboard_designer_menu_save_view'],
		            views : [[menu_ids['dashboard_designer_save_form'], 'form']],
		            type : 'ir.actions.act_window',
		            target:'new',
		            context : {'dashboard_data': myDashboard.current_dashboard.get_data(), 'task' : do_task},
		            flags : {
		                search_view: false,
		                sidebar : false,
		                views_switcher : false,
		                action_buttons : false,
		                pager: false,
		                designer : true
		            }
		        }, function(){
		        	$.when(new openerp.web.Model(myDashboard.model).get_func("load_data_after_save")().pipe(function(result){
		        		if(result){
                            myDashboard.current_dashboard.load_from_attr(result);
		        			//myDashboard.current_dashboard.state = result['state'];
                            myDashboard.load_state();
		        			switch(task)     {
                                case 'open' : myDashboard.open_dialog(); break;
                                case 'new' : myDashboard.create_new_dashboard(); break;
                                case 'start': myDashboard.start(); break;
                                /*
                                 do_action = 'save';
                                 if(action == 'open')
                                 do_action = 'save_open';
                                 if (action == 'new')
                                 do_action = 'save_new';*/
                            }
                            myDashboard.store_local('save');
			        	}
                        //else setTimeout("myDashboard.local_save_flag();", 50);
			        }));
			      });
	              action_manager.dialog.stop();
		          attribs = {'title': (_lt(title)).toString(), 'width' : with_dialog}
		          action_manager.dialog.open(attribs);
	            }
		},

        //Manage flag to show save dialog
        local_save_flag: function(){
            local_save = false;
        },

        //Open dashboard or Creaete new if no exist from database by id
	    open_dashboard: function(init, id){
            myDashboard = this;
            if(id && myDashboard.current_dashboard && myDashboard.current_dashboard.id == id)
                return;
            open_function =  id ? "get_dashboard_data" : "open_saved";
    		$.when(new openerp.web.Model(myDashboard.model).get_func(open_function)(id).pipe(function(result){
    			if(result){
    				id = result['id'];
	        		name = result['name'];
		            category = result['category'];
		            layout = result['layout_type'];
		            board_1 = result['board_1'];
		            board_2 = result['board_2'];
		            board_3 = result['board_3'];
		            board_4 = result['board_4'];
                    filters = result['filters'];
                    myDashboard.current_dashboard = new Dashboard(id, name, category, layout, board_1, board_2, board_3, board_4, filters,true);
                    myDashboard.common_page.resize();
                    myDashboard.current_dashboard.state = 'saved';
                    myDashboard.store_local('clear');
                    myDashboard.load_events();
                    myDashboard.loads_and_efect(true, true);
		        }
		        else
                    myDashboard.create_new_dashboard();
				}));
	    },

        //Execute functions by actions or Open menu By id
        do_event: function(action, id){
            myDashboard = this;
            switch(action){
                case 'open' : myDashboard.open_dialog(); break;
                case 'new' : myDashboard.create_new_dashboard(); break;
                case 'export' : myDashboard.export_to_menu(); break;
                case 'start' : myDashboard.start(); break;
                case 'open_menu' : myDashboard.common_page.open_menu(id);
            }
        },

/*********************** Dialogs ***************************/
        //Show Open dialog
        open_dialog: function(){
            this.search_create_popup("search");
        },

        //Popup to show open dialog and events
        search_create_popup: function(view, ids, context, model) {
            myDashboard = this;
            var resultmode = true;
            my_model = model;
            if(!model)
                model = myDashboard.model;

            var modelrelated = model;
            myDashboard.rpc({
                url: '/web/dataset/call',
                async: false
            }, {
                model: 'ir.model.access',
                method: 'check',
                args: [modelrelated, 'create', false]
            }).then(function (result) {
                resultmode = result
            });
            var pop = new openerp.web.form.SelectCreatePopup(this);
            pop.select_element(
                modelrelated,
                {
                    title:  _t("Open dashboard"),
                    initial_ids:  ids,
                    initial_view: view,
                    disable_multiple_selection: true,
                    list_view_options:{
                        // records can be selected one by one
                        'selectable': false,
                        // list rows can be deleted
                        'deletable': true,
                        // whether the column headers should be displayed
                        'header': true,
                        // display addition button, with that label
                        'addable': null,
                        // whether the list view can be sorted, note that once a view has been
                        // sorted it can not be reordered anymore
                        'sortable': true,
                        // whether the view rows can be reordered (via vertical drag & drop)
                        'reorderable': true,
                        // display an edit icon linking to form view
                        'isClarkGable': false,
                        'limit' : 10
                    }
                },
                [],
                //myDashboard.build_domain(),
                //new openerp.web.CompoundContext(myDashboard.build_context(), context || {})
                context
            );
            pop.on_select_elements.add(function(element_ids) {
                myDashboard.open_dashboard(false, element_ids[0]);
            });
            pop.dataset.on_unlink.add(function(element_ids) {
				
				if(element_ids[0] && myDashboard.current_dashboard && myDashboard.current_dashboard.id == element_ids[0]){

                    myDashboard.create_new_dashboard();
				};
				return new openerp.web.Model(modelrelated).get_func("delete_dashboard")(element_ids[0]).pipe(function(){

                    myDashboard.load_state();
				});
				
			});
        },

        //All question dialogs and actions to do after any choice
		question_dialog: function(action, id){
            myDashboard = this;
            if (!myDashboard.current_dashboard.ready_to_save())
                return myDashboard.do_event(action, id);
			title = _lt('Save dashboard');
            var text_tr = _lt('Note:</b> The changes wil be lost.</p>')
            var img =  '<img id="question" src="/df_bi_dashboard_designer/static/src/img/confirm.png"/>'
            var text = '<div id="text"><p>' + title + ' <b id="dashboard_name">"' + myDashboard.current_dashboard.name+
                '"</b></p>' + '<p><b id="note">' + text_tr +'</div>';
            var body = '<div class="dialog_question">' + img + text + '</div>';
            if (id) title += _lt(' and go to menu');
			var dialog = new openerp.web.Dialog(this,{
		 		width: '35%',
		     	title: title,
		     	close: _.bind(myDashboard.current_dashboard.load_layout, this),
		     	buttons : [
		     		{text: _t("Yes"), click: function() { myDashboard.save_dashboard(action, id); $(this).dialog('destroy');}},
	                
	                {text: _t("No"), click: function() {
                        myDashboard.do_event(action, id);
	                	$(this).dialog('destroy');
	                }},
	                {text: _t("Cancel"), click: function() { $(this).dialog('destroy'); }},
	            ]	                
		     }).open();
		     dialog.$element.append(body);	    }
    });
}