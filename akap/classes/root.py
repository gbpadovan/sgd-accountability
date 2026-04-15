"""
# Python 3.8
"""
class Root(object):
    """'SuperClass' ou 'SuperObject' de onde todas as outras
    classes vão herdar.Somente esta classe está ligada a 'object'.
    """

    def __init__(self, **kwargs):
        mro = type(self).__mro__
        assert mro[-1] is object
        if mro[-2] is not Root:
            raise TypeError(
                "all top-level classes in this hierarchy must inherit from 'Root' SuperObject",
                "the last class in the MRO should be SuperObject",
                f"mro={[cls.__name__ for cls in mro]}"
            )

        # super().__init__ is guaranteed to be object.__init__
        init = super().__init__
        init()