
################################################################################
##                                                                            ##
##  This file is part of MCPL (see https://mctools.github.io/mcpl/)           ##
##                                                                            ##
##  Copyright 2015-2026 MCPL developers.                                      ##
##                                                                            ##
##  Licensed under the Apache License, Version 2.0 (the "License");           ##
##  you may not use this file except in compliance with the License.          ##
##  You may obtain a copy of the License at                                   ##
##                                                                            ##
##      http://www.apache.org/licenses/LICENSE-2.0                            ##
##                                                                            ##
##  Unless required by applicable law or agreed to in writing, software       ##
##  distributed under the License is distributed on an "AS IS" BASIS,         ##
##  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  ##
##  See the License for the specific language governing permissions and       ##
##  limitations under the License.                                            ##
##                                                                            ##
################################################################################

#The description of figures which the plotting backends draw.

__all__ = []

def _line_style( color ):
    return color % 10, ( 'solid', 'dashed', 'dotted' )[ ( color // 10 ) % 3 ]

def _item_color( item, k ):
    return item.color if item.color is not None else k

class StepHist:
    def __init__( self, edges, values, label = None, color = None ):
        self.edges, self.values, self.label = edges, values, label
        self.color = color

class Hist2D:
    def __init__( self, xedges, yedges, values, logz = True ):
        self.xedges, self.yedges, self.values = xedges, yedges, values
        self.logz = logz

class Bars:
    def __init__( self, labels, values, horizontal = False, colors = None ):
        self.labels, self.values, self.horizontal = labels, values, horizontal
        self.colors = colors

class Scatter3D:
    def __init__( self, x, y, z, label = None, color = None ):
        self.x, self.y, self.z, self.label, self.color = x, y, z, label, color

class Text:
    def __init__( self, text ):
        self.text = text

class Panel:
    #With aspect, the y axis is aspect times as long per unit as the x axis
    #(in 3D plots, any aspect gives equal scales).
    def __init__( self, title = None, xlabel = None, ylabel = None,
                  logx = False, logy = False, xlim = None, ylim = None,
                  items = None, zlabel = None, aspect = None ):
        self.title, self.xlabel, self.ylabel = title, xlabel, ylabel
        self.zlabel, self.aspect = zlabel, aspect
        self.logx, self.logy, self.xlim, self.ylim = logx, logy, xlim, ylim
        self.items = list(items or [])
    def add( self, item ):
        self.items.append(item)
        return item

def _map_texts( figure, fct ):
    import copy
    fig = copy.deepcopy(figure)
    def f( t ):
        return fct(t) if isinstance(t,str) else t
    fig.title = f(fig.title)
    for p in fig.panels:
        if p is None:#(an empty cell of the grid)
            continue
        p.title, p.xlabel, p.ylabel = f(p.title), f(p.xlabel), f(p.ylabel)
        p.zlabel = f(getattr(p,'zlabel',None))
        for item in p.items:
            if isinstance(item,( StepHist, Scatter3D )):
                item.label = f(item.label)
            elif isinstance(item,Bars):
                item.labels = [ f(lbl) for lbl in item.labels ]
            elif isinstance(item,Text):
                item.text = f(item.text)
    return fig

class Figure:
    def __init__( self, title = None, panels = None, nrows = 1, ncols = 1 ):
        self.title = title
        self.panels = list(panels or [])
        self.nrows, self.ncols = nrows, ncols
    def add( self, panel ):
        self.panels.append(panel)
        return panel
