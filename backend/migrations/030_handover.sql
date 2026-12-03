CREATE TABLE checkout_slips (
    promise bigint PRIMARY KEY REFERENCES promises(id),
    form_code text NOT NULL UNIQUE, out_day date NOT NULL, volunteer text NOT NULL
);
CREATE TABLE return_slips (
    promise bigint PRIMARY KEY REFERENCES promises(id),
    form_code text NOT NULL UNIQUE, returned_on date NOT NULL, state_note text NOT NULL,
    accepted_by text NOT NULL
);
