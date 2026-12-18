dhtmlx.chart.line.pvt_render_line = function (a, b, c, d, e, f) {
    e = this.C(a, b, c, d, e);
    var g = Math.floor(e.cellWidth / 2);
    if (b.length) for (var i = this.p(b[0], c, d, e), j = this.e.offset ? c.x + e.cellWidth * 0.5 : c.x, k = j, h = 1; h <= b.length; h++) {
        var m = Math.floor(e.cellWidth * h) - 0.5 + k;
        if (b.length != h) {
            var l = this.p(b[h], c, d, e);
            this.i(a, j, i, m, l, this.e.line.color(b[h - 1]), this.e.line.width);
        }
        this.M(a, j, i, b[h - 1], !! this.e.offset);
        f.addRect(b[h - 1].id, [j - g, i - g, j + g, i + g], 0);
        i = l;
        j = m;
    }
};