##############################################################################
#
# Copyright (c) 2001, 2002 Zope Foundation and Contributors.
# All Rights Reserved.
#
# This software is subject to the provisions of the Zope Public License,
# Version 2.1 (ZPL).  A copy of the ZPL should accompany this distribution.
# THIS SOFTWARE IS PROVIDED "AS IS" AND ANY AND ALL EXPRESS OR IMPLIED
# WARRANTIES ARE DISCLAIMED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
# WARRANTIES OF TITLE, MERCHANTABILITY, AGAINST INFRINGEMENT, AND FITNESS
# FOR A PARTICULAR PURPOSE.
#
##############################################################################
"""Generic Python Expression Handler
"""

class PythonExpr(object):

    def __init__(self, name, expr, engine):
        """TODO: Implement this function"""
        self._name = name
        self._expr = expr
        self._engine = engine
        self._code = self._compile(expr, '<string>')

    def _compile(self, text, filename):
        """TODO: Implement this function"""
        try:
            # Try to compile as an expression first
            return compile(text, filename, 'eval')
        except SyntaxError:
            # If that fails, compile as a statement
            return compile(text, filename, 'exec')

    def _bind_used_names(self, econtext, builtins):
        """TODO: Implement this function"""
        # Create a namespace combining builtins and econtext
        namespace = {}
        if builtins is not None:
            namespace.update(builtins)
        if hasattr(econtext, 'vars'):
            namespace.update(econtext.vars)
        elif hasattr(econtext, '__dict__'):
            namespace.update(econtext.__dict__)
        return namespace

    def __call__(self, econtext):
        """TODO: Implement this function"""
        builtins = getattr(econtext, '_builtins', None)
        namespace = self._bind_used_names(econtext, builtins)
        
        try:
            if self._code.co_flags & 0x20:  # CO_GENERATOR flag
                # Handle generator expressions
                return eval(self._code, namespace)
            else:
                # Try eval first (for expressions)
                try:
                    return eval(self._code, namespace)
                except SyntaxError:
                    # Fall back to exec (for statements)
                    exec(self._code, namespace)
                    return namespace.get('result', None)
        except:
            # If eval fails, try exec
            exec(self._code, namespace)
            return namespace.get('result', None)

    def __str__(self):
        """TODO: Implement this function"""
        return self._expr

    def __repr__(self):
        """TODO: Implement this function"""
        return "PythonExpr(%r, %r)" % (self._name, self._expr)


class ExprTypeProxy(object):
    '''Class that proxies access to an expression type handler'''
    def __init__(self, name, handler, econtext):
        self._name = name
        self._handler = handler
        self._econtext = econtext

    def __call__(self, text):
        return self._handler(self._name, text,
                             self._econtext._engine)(self._econtext)
