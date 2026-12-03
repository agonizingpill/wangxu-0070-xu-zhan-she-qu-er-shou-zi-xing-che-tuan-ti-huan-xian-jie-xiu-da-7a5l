CREATE TABLE rides (
    code text PRIMARY KEY, route_name text NOT NULL, departure date NOT NULL,
    return_day date NOT NULL CHECK(return_day>=departure)
);
CREATE TABLE repairs (
    code text PRIMARY KEY, rider text NOT NULL, own_bike text NOT NULL,
    ride text NOT NULL REFERENCES rides(code), admitted date NOT NULL,
    kind text NOT NULL CHECK(kind IN('fender','rack','lamp_mount')),
    fit text NOT NULL CHECK(fit IN('compact','regular','long')),
    state text NOT NULL DEFAULT 'received' CHECK(state IN('received','workshop','ready')),
    finished date CHECK(finished>=admitted)
);
CREATE TABLE repair_history (
    ref text PRIMARY KEY, kind text NOT NULL CHECK(kind IN('fender','rack','lamp_mount')),
    observed_days int NOT NULL CHECK(observed_days BETWEEN 1 AND 120),
    done boolean NOT NULL
);
CREATE TABLE repair_forecasts (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    repair text NOT NULL REFERENCES repairs(code), stats jsonb NOT NULL,
    sample_hash char(64) NOT NULL
);
