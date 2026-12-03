CREATE TABLE spares (
    code text PRIMARY KEY, fit text NOT NULL CHECK(fit IN('compact','regular','long')),
    inspection_ref text NOT NULL UNIQUE, inspected_on date NOT NULL
);
CREATE TABLE promises (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    repair text NOT NULL REFERENCES repairs(code), spare text NOT NULL REFERENCES spares(code),
    quote bigint NOT NULL REFERENCES repair_forecasts(id),
    rider text NOT NULL, starts_on date NOT NULL, due_on date NOT NULL CHECK(due_on>=starts_on),
    return_work date NOT NULL, pledged_by text NOT NULL,
    stage text NOT NULL DEFAULT 'reserved' CHECK(stage IN('reserved','checked_out','returned','cancelled'))
);
CREATE UNIQUE INDEX open_promise_per_repair ON promises(repair) WHERE stage IN('reserved','checked_out');
CREATE UNIQUE INDEX only_one_physical_loan_per_rider ON promises(rider) WHERE stage='checked_out';
