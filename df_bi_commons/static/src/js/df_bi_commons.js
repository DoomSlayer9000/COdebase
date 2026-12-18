
openerp.df_bi_commons = function (openerp) {

	var _t = openerp.web._t,
        _lt = openerp.web._lt;
    var QWeb = openerp.web.qweb;
    
    
    openerp.web.views.add('df.bi.commons', 'openerp.df_bi_commons.Widget');
    
    openerp.df_bi_commons.Widget = openerp.web.View.extend({
    	
        template: 'template_commons',
        
        init: function(parent) {
        	
        	this._super(parent);
        	this.otable = null;
        	
        	
        	
		},
		
		widget_render : function (widget_id,filter_list){
			
			var self = this;
			$('#viewer-help').hide();
			return new openerp.web.Model("df.bi.widget").get_func("get_by_id")(widget_id).pipe(function(widget) {
				
				var rows = [];
				var filters = [];
				var filter_count = 0;
				for(var i=0,j=widget.rows.length; i<j; i++){
				  
				  	var string = widget.rows[i]['numerical_id'];
				   	rows[i] = {'numerical_id':string};
				   	if(widget.rows[i]['filter_id'] != ''){
				   		
				   		filters[filter_count] = widget.rows[i]['filter_id'];
				   		filter_count++;
				   		
				   	}
				  
				};
				var columns = [];
				for(var i=0,j=widget.columns.length; i<j; i++){
				  
				  	var string = widget.columns[i]['numerical_id'];
				   	columns[i] = {'numerical_id':string};
				   	if(widget.columns[i]['filter_id'] != ''){
				   		
				   		filters[filter_count] = widget.columns[i]['filter_id'];
				   		filter_count++;
				   		
				   	}
				  
				};
				var measures = [];
				for(var i=0,j=widget.measures.length; i<j; i++){
				  	
				  	var string = widget.measures[i]['numerical_id'];
				   	measures[i] = {'numerical_id':string};
				  
				};
				if(filter_list.length != 0){
					
					filters = filter_list;
					
				}
				if(widget['type'] == 'table'){
					
					self.render_in_table_mode(rows,columns,filters,measures,widget.cube.name,widget.schema.name,widget_id);
					
				}
				else if (widget.columns.length != 0 || widget.measures.length != 0){
					
					self.render_in_graph_mode(rows,columns,filters,measures,widget.cube.name,widget.schema.name,widget_id,widget['type'],widget['name']);
				}
				var dashboards_filter_data = {'columns':widget.columns,'rows':widget.rows,'cube_name':widget.cube.name,'schema_name':widget.schema.name}
				return dashboards_filter_data;
				
				
				
            });
			
		},
		render_in_graph_mode : function(rows,columns,filters,measures,cube_name,schema_name,widget_id,type,title) {
			
			var self = this;
			return new openerp.web.Model("df.bi.schema").get_func("request")(rows,columns,filters,measures,cube_name,schema_name,type).pipe(function(result) {

				self.draw_graph(result,widget_id,type,title);
				
            });
			
		},
		
		draw_graph : function(result,widget_id,type,title) {
			
			$('#viewer-help').hide();
			this.clear();
			if(!widget_id){
			   	
		   		widget_id = 'viewer';
		   	
		    }
			var div = '<div id="chart_'+widget_id+'"></div>';
			$(this.$element).append(div);
			var h = $('#chart_'+widget_id).parent().parent().height();
			var w = $('#chart_'+widget_id).parent().parent().width();
			var xAxisSize = 0.40 * h * result["max_length"]/60;
			if(xAxisSize < 80){
				
				xAxisSize = 80;
			}
		    switch (type){
		    	
		    	case 'bar' : {
		    		
		    		var chart = new pvc.BarChart({
					    canvas: "chart_"+ String(widget_id),
					    width:  w,
					    height: h,
					    title:  title,
					    yAxisFullGrid: true,
					    orientation: 'vertical',
					    animate: true,
					    //legend:  true,
					    legendPosition: "right",
					    xAxisSize: xAxisSize,
					    legendSize : w * 0.25,
					    showValues: false,
					    stacked: false,
					    extensionPoints: {
					    	
					        //bar_lineWidth:5,
					        xAxisLabel_textAngle: 1,
					    	xAxisLabel_textAlign: "top",
					    	xAxisLabel_textBaseline: "top"
					    }
					});
					 /* var plot4 = $.jqplot("chart_"+ String(widget_id), result['resultset'], {
					      title: 'Stacked Bar Chart with Cumulative Point Labels',
					      //stackSeries: true,
					      seriesDefaults: {
					          renderer: $.jqplot.BarRenderer
					      },
					      axesDefaults: {
					      	
					        
					      },
					      legend: {
				                show: true,
				                location: 'e',
				                //placement: 'outside'
				          },  
					      axes: {
						          xaxis:{
						          	
						          	renderer:$.jqplot.CategoryAxisRenderer,
						          	ticks : result['ticks'],
						          	tickRenderer: $.jqplot.CanvasAxisTickRenderer ,
						          	labelRenderer: $.jqplot.CanvasAxisLabelRenderer,
							        tickOptions: {
							          angle: 15,
							        }
					          	
					          	
					          	}
					      }
					  });*/
		    		
		    	};break;
		    	case "line" : {
		    		
		    		var chart = new pvc.LineChart({
					    canvas: "chart_"+ String(widget_id),
					    width:  w,
					    height: h,
					    title:  title,
					    yAxisFullGrid: true,
					    orientation: 'vertical',
					    animate: true,
					    //legend:  true,
					    legendPosition: "right",
					    xAxisSize: xAxisSize,
					    legendSize : w * 0.25,
					    showValues: false,
					    stacked: false,
					    showDots: true,
					    extensionPoints: {
					    	
					        //bar_lineWidth:5,
					        xAxisLabel_textAngle: 1,
					    	xAxisLabel_textAlign: "top",
					    	xAxisLabel_textBaseline: "top"
					    }
					});
		    		
		    	};break;
		    	case "pie" : {
		    		
			    		
				        var chart = new pvc.PieChart({
				          canvas: "chart_"+ String(widget_id),
				          width: w,
				          height: h,
				          animate: true,
				          title: title,
				          //legend: true,
				          legendPosition: "right",
				          legendSize : w * 0.5,
				          showTooltips: true,
				          showValues: false,
				          //innerGap: 0.8,
				          //showValues: true,
				          //explodedSliceIndex: 4,
				          //explodedSliceRadius: 15,
				          //colors: ["#8ED300","#7CB021","#568000","#3A3A3A","#969696","#F5F4F2"],
				          extensionPoints: {
				            /*base_fillStyle: "lightgray",
				            title_fillStyle: "lightblue",
				            titleLabel_font: "16px sans-serif",
				            legend_fillStyle: "green",
				            chart_fillStyle: "#eee"*/
				          }
				        });
				          
					};break;
		    	
		    }
		    try{
				
				chart.setData(result,{
				    crosstabMode: true,
				    seriesInRows: false
				
				});
				chart.render();
			}
			catch(e){
                $("#dialog-graph-pie").dialog({
					resizable: false,
					height:155,
					width:270,
					modal: true,
					buttons: [
						{text : _t("Acept"), click: function() {
							$(this).dialog('close');
						}}
					]
				});
            }
		


			
			
		},
		render_in_table_mode : function(rows,columns,filters,measures,cube_name,schema_name,widget_id) {
			
			var self = this;
			var column_count = columns.length;
			var rows_count = rows.length;
			var measures_count = measures.length;
			return new openerp.web.Model("df.bi.schema").get_func("request")(rows,columns,filters,measures,cube_name,schema_name,"table").pipe(function(result) {

				self.draw_table(result,column_count,rows_count,measures_count,widget_id);
				
            });
			
		},
		
		draw_table : function  (result,column_count,rows_count,measures_count,widget_id) {
		  		
		  		
		  	   $('#viewer-help').hide();
		   	   this.clear();
		   	   this.fc = null;
			   if(this.otable != null){
			   	
					this.otable.fnDestroy("true");
					this.otable = null;			   	
			   }
			   if(!widget_id){
			   	
			   		widget_id = 'viewer';
			   	
			   }
			   var div = '<div id="table_'+widget_id+'">'+result+'</div>';
			   $(this.$element).append(div);
			   //$('#viewer-help').hide();
			   //$('#commons-container').show();
			   //this.$element.html(result);
			   //console.log($("#table_data").html());
			   //$(div).appendTo(this.$element);
			   
			   $table = $("#table_"+widget_id+">table");
			    this.otable = $table.dataTable({
			   	
			    "sScrollY": "1px",
				"bPaginate": false,
				"bSort": false,
				"sScrollX": "100%",
				"bScrollCollapse": true,
				"bSortClasses": false,
				//"sDom": 'T<"clear">lfrtip',
				//"sDom": 'lfr<"fixed_height"t>ip',
				//"bAutoWidth": false,
				/*"oTableTools": {
					"sSwfPath": "/df_bi_commons/static/lib/copy_csv_xls_pdf.swf",
					//"aButtons": ["pdf","print"]
					"aButtons": ["csv"]
				},*/
				 "oLanguage": {
					
		            "sZeroRecords": _t("Nothing found - sorry"),
		            "sInfo": _t("Showing _START_ to _END_ of _TOTAL_ records"),
		            "sInfoEmpty": null,//_t("Showing 0 to 0 of 0 records"),
		            "sInfoFiltered": _t("(filtered from _MAX_ total records)"),
		            'sSearch': _t("Search"),
		        }
			   	
			   });
			   
			   if(rows_count == 0){
			   	
		   			this.fc = new FixedColumns(this.otable , {
		   	
			 			"iLeftColumns": 1,
			 		});
			 		
			   }
			   if(rows_count != 0 && column_count !=0){
			   	  
			   	  this.fc = new FixedColumns(this.otable , {
			   	
			 		"iLeftColumns": rows_count
					
		 	    	});
		 	    	
	 	    	  //$('.dataTables_scroll').prev().children().css('color', 'red');
			 	}
			 	this.redraw(column_count,rows_count,widget_id)
			 	var self = this;
			 	$("#table_"+widget_id+" input").bind("keyup",function(){
			 		
			 		self.redraw(column_count,rows_count,widget_id);
			 		
			 	});
			   
			 	
		   
		},
		clear : function(){
			
			this.$element.empty();
		},
		redraw : function (column_count,rows_count,widget_id) {
			
			
			if(!widget_id){
			   	
		   		widget_id = 'viewer';
		   	
		   }
			var w_h  = $('#table_'+widget_id).parent().parent().height();
		   if(column_count == 0){		
		   		 		
		 	    $('.dataTables_scrollBody td:nth-child(-n+'+rows_count+')').css('text-align', 'left');
				var w_h  = $('#table_'+widget_id).parent().parent().height() - 18;
				$('.dataTables_info').css("padding-top","23px");
		   }
			 	
			 	
			 	var wrap_h = $('#table_'+widget_id+ ' div.dataTables_wrapper').height();
			var h = w_h - wrap_h;
			$('#table_'+widget_id+' div.dataTables_scroll').height(h);
			this.otable.fnSettings().oScroll.sY = h;
			 	//this.redraw();
			 	
			
			this.otable.fnDraw();
			if(this.fc){
				
				this.fc.fnRedrawLayout();
			}
			
			this.otable.fnAdjustColumnSizing();
			
			$('#base_table>thead').html('');
		 	if((rows_count != 0) && (column_count !=0)){
		   	  
	 	    	$('table.dataTable td').css("padding","0 10px");
	 	    	$('table.dataTable thead th').css("padding","0px 0 0 10px");
	 	    	$('.DTFC_LeftWrapper td').css('text-align', 'left');
		 	}
		 	$('.dataTables_info').hide();
		  
		},
		
		
    });	
    //Action new
    openerp.web.FormView.include({
        on_button_new: function(){
            
           if(this.model == 'df.bi.widget' && !this.options.designer){
                openerp.webclient.action_manager.do_action({type: 'ir.actions.client', tag: 'df.bi.viewer.ui'});
                $('.oe_secondary_submenu_item.active').removeClass('active').prev().addClass('active');
                return $.Deferred().promise();
            }
            if(this.model == 'df.bi.dashboard' && !this.options.designer){
            	openerp.webclient.action_manager.do_action({type: 'ir.actions.client', tag: 'df.bi.dashboard_interface.ui'});
            	$('.oe_secondary_submenu_item.active').removeClass('active').prev().addClass('active');
            	return $.Deferred().promise();
            }
            if(this.model == 'df.bi.etl.tool.transformation' && !this.options.designer){
            	openerp.webclient.action_manager.do_action({type: 'ir.actions.client', tag: 'df.bi.etl.tools.ui'});
            	$('.oe_secondary_submenu_item.active').removeClass('active').parent().next().addClass('active');
            	return $.Deferred().promise();
            }
            if(this.model == 'df.bi.etl.tool.jobs' && !this.options.designer){
            	openerp.webclient.action_manager.do_action({type: 'ir.actions.client', tag: 'df.bi.etl.tools.ui'});
            	$('.oe_secondary_submenu_item.active').removeClass('active').parent().next().addClass('active');
            	return $.Deferred().promise();
            }
            return this._super();
        },
    });
    
    
};

