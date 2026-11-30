from element_utils import build_critical_section_with_finallyfrom routing.walkstyle.walkstyle_enums import WalkStylePriority, WalkStyleRunAllowedFlagsfrom routing.walkstyle.walkstyle_tuning import TunableWalkstylefrom sims4.tuning.tunable import AutoFactoryInit, HasTunableFactory, TunableEnumEntry, Tunable, TunableEnumFlagsfrom uid import unique_id
@unique_id('request_id')
class WalkStyleRequest(HasTunableFactory, AutoFactoryInit):
    FACTORY_TUNABLES = {'walkstyle': TunableWalkstyle(description='\n            The locomotion resource (i.e. walkstyle) to request. Depending\n            on the tuned priority and other requests active on the Sim, this\n            may or may not apply immediately.\n            ', pack_safe=True), 'priority': TunableEnumEntry(description='\n            The priority of the walkstyle. Higher priority walkstyles will take\n            precedence over lower priority. Equal priority will favor recent\n            requests.\n            ', tunable_type=WalkStylePriority, default=WalkStylePriority.INVALID, invalid_enums=(WalkStylePriority.INVALID,)), 'can_replace_with_short_walkstyle': Tunable(description='\n            If checked, this walkstyle can be replaced with the short walkstyle\n            tuned on the routing component if the path distance is shorter than \n            the short walkstyle distance (also tuned on the routing component).\n            \n            Note that if you never want a certain walkstyle to be replaced \n            by the default short walkstyle, you can use the "short walkstyle \n            map" (also on the routing component) to override it. \n            \n            Also note that if this walkstyle ends up being replaced via \n            "Combo Walktyle Replacements" (also on the routing component), the \n            replaced walkstyle will not adhere to this tuning. \n            ', tunable_type=bool, default=True), 'additional_run_flags': TunableEnumFlags(description='\n            Define where the Sim is allowed to run with the walkstyle. It is\n            combined with Run Allowed Flags from the Routing Component and\n            any Additional Run Flags from walkstyle overrides. These flags\n            may be removed by Removed Run Flags from walkstyle overrides.\n            \n            NOTE: This is *additive*, meaning the resulting run flags for a Sim\n            are defined by the default tuning plus all overrides. However,\n            Removed Run Flags is applied last.\n            ', enum_type=WalkStyleRunAllowedFlags, allow_no_flags=True), 'removed_run_flags': TunableEnumFlags(description='\n            Modify a Sim\'s ability to run. It may disable any Run Allowed\n            Flags from the Routing Component or Additional Run Flags added\n            by walkstyle overrides.\n            \n            NOTE: This is *additive* with respect to all overrides, and is\n            applied to the combination of the default tuning plus\n            Additional Run Flags from all overrides.\n            \n            e.g.: The default behavior for a human is to exclusively run\n            outdoors. A hypothetical "excitable" trait might add the ability to\n            run indoors (meaning the total result is indoors+outdoors). However,\n            the "pregnant" trait might remove the ability to run (both outdoors\n            and indoors), effectively preventing the Sim from running at all.\n            ', enum_type=WalkStyleRunAllowedFlags, allow_no_flags=True)}

    def __init__(self, obj, *args, can_replace_with_short_walkstyle:bool=True, additional_run_flags:int=0, removed_run_flags:int=0, **kwargs):
        super().__init__(*args, can_replace_with_short_walkstyle=can_replace_with_short_walkstyle, additional_run_flags=additional_run_flags, removed_run_flags=removed_run_flags, **kwargs)
        self._obj = obj.ref()

    def start(self, *_, **__):
        obj = self._obj()
        if obj is None:
            return
        if not int(self.walkstyle):
            return
        obj.request_walkstyle(self, self.request_id)

    def stop(self, *_, **__):
        obj = self._obj()
        if obj is None:
            return
        obj.remove_walkstyle(self.request_id)

    def __call__(self, sequence=()):
        return build_critical_section_with_finally(self.start, sequence, self.stop)
