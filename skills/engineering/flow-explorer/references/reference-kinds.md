# Kinds of reference

These are the kinds of reference that we thought of. There may be more. Sweep at least every one of these, and record each other kind that you meet.

Use this list in the sweep, when the exploration seems done. A target is referenced in many ways, and a search for its name reaches only some of them. For each kind, ask: is it covered already, and does it apply? For each kind that applies and is not covered, enumerate all the instances, not only the first one. Record each kind that you skip, with a short reason.

For kinds 2 to 6, the receiver, the holder, the wrapper, the base type, or the registration point becomes a new target: explore it with every kind. The same kinds apply upstream, to what the target itself calls, receives, looks up, wraps, inherits, and runs inside.

## 1. Called directly

- **What:** code invokes the target by its name.
- **Enumerate:** search every form of the name (alias, re-export, string, other case style) in each repository and language in scope. Include calls on each type that can hold the target (see kind 5).
- **Follow next:** each caller. It becomes the next step of the path.
- **Probe:** a stack print at the target while you run the caller's entry point. Or rename the target, and list everything that the build, the type checker, and the tests report.

## 2. Passed

- **What:** the target is given as a value: an argument, a callback, a handler, a strategy, or a dependency. The code that passes it does not call it.
- **Enumerate:** search each place where the name appears as a value and not as a call: a function or method reference, a lambda that only wraps it, a constructor argument, a dependency binding.
- **Follow next:** the receiver, and each place where the receiver calls what it got.
- **Probe:** a stack print at the target shows the receiver's frame.

## 3. Stored

- **What:** the target is held in a field, a registry, a map, a plugin list, or a dependency injection container, and looked up later.
- **Enumerate:** search each place that stores it (assigns, registers, binds, adds to a list), and record the field or the key. Then search every read of that field and every lookup by that key, also keys built from strings.
- **Follow next:** the holder, and each lookup.
- **Probe:** a log at the registration and at each lookup. Or remove the registration in a copy, and see what fails.

## 4. Wrapped

- **What:** the target is inside a decorator, a proxy, or an adapter. Callers reference the wrapper, not the target.
- **Enumerate:** search each wrap: a decorator line, the creation of a proxy, an adapter that delegates to the target.
- **Follow next:** the wrapper, with every kind.
- **Probe:** a stack print at the target shows the wrapper's frames.

## 5. Inheritance and interfaces

- **What:** the target is a base type, an interface, an implementation, or a method of one. The runtime picks which code runs.
- **Enumerate:** every subclass and every implementation, transitively: subclasses of subclasses, mixins, modules included into it, implementations in other packages and repositories, generated classes. For each method, every override. Use the most exact provider for the type hierarchy (see `providers.md`), and also search for the type name after the inheritance words of the language, because a hierarchy provider can miss dynamic and cross-package cases. Then every caller of the base type or the interface: any of them can dispatch to the target.
- **Follow next:** each caller of the base type, and each override.
- **Probe:** a stack print at the target while you run each caller of the base type. Or make the target raise an error, and run the tests.

## 6. Invoked implicitly

- **What:** the framework or the runtime runs the target with no reference in the flow (implicit invocation, inversion of control): middleware, interceptors, filters, lifecycle hooks, event, signal, and ORM listeners, database triggers, aspect advice, global decorators, and methods that a naming convention selects.
- **Enumerate:** search the registration or the convention: config, annotations, the registration call, a name pattern that the framework scans. Then list every flow that passes that point: each route that a middleware wraps, each save that fires a listener, each write that fires a trigger.
- **Follow next:** each flow through that point.
- **Probe:** a stack print at the target is the best probe. The framework's frames show the point, and the runs show which flows reach it.

## 7. Test doubles

- **What:** mocks, stubs, and fakes of the target in tests. They show who expects the target as a collaborator.
- **Enumerate:** search the tests for the name next to the mocking calls of the test framework, and for fakes that implement the same interface.
- **Follow next:** the code under test that gets the double. Search the production code that gives it the real target: that wiring is a path.
- **Probe:** run that code with the real target.
