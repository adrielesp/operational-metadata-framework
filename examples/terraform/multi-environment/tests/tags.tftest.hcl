variables {
  organization = "sodapopco"
}

run "minimal" {
  command = plan

  variables {
    environment   = "prod"
    manifest_path = "../../minimal/omd.yaml"
  }

  assert {
    condition     = length(output.tags) == 10 && output.tags["sodapopco:workload:owner"] == "inventory-engineering"
    error_message = "Expected ten tags and the accountable workload owner."
  }
}

run "complete" {
  command = plan

  variables {
    environment   = "prod"
    manifest_path = "../../../tests/fixtures/v2/valid/complete.yaml"
  }

  assert {
    condition = (
      length(output.tags) == 11 &&
      !contains(keys(output.tags), "sodapopco:business:market") &&
      output.tags["sodapopco:source:path"] == "services/inventory-monitor" &&
      alltrue([for key, value in run.minimal.tags : lookup(output.tags, key, null) == value])
    )
    error_message = "Expected the same ten baseline tags plus source path, and no market tag."
  }
}

run "dev_environment" {
  command = plan
  variables {
    environment   = "dev"
    manifest_path = "environments/dev/omd.yaml"
  }
  assert {
    condition     = length(output.tags) == 10 && output.tags["sodapopco:deployment:environment"] == "dev"
    error_message = "Expected the selected dev manifest."
  }
}

run "stage_environment" {
  command = plan
  variables {
    environment   = "stage"
    manifest_path = "environments/stage/omd.yaml"
  }
  assert {
    condition     = length(output.tags) == 10 && output.tags["sodapopco:deployment:environment"] == "stage"
    error_message = "Expected the selected stage manifest."
  }
}

run "prod_environment" {
  command = plan
  variables {
    environment   = "prod"
    manifest_path = "environments/prod/omd.yaml"
  }
  assert {
    condition     = length(output.tags) == 10 && output.tags["sodapopco:deployment:environment"] == "prod"
    error_message = "Expected the selected prod manifest."
  }
}

run "environment_mismatch" {
  command = plan
  variables {
    environment   = "prod"
    manifest_path = "environments/dev/omd.yaml"
  }
  expect_failures = [output.tags]
}

run "empty_manifest_path" {
  command = plan

  variables {
    environment   = "dev"
    manifest_path = ""
  }

  expect_failures = [var.manifest_path]
}

run "custom_tags" {
  command = plan
  variables {
    environment   = "prod"
    manifest_path = "../../custom-tags/omd.yaml"
  }
  assert {
    condition = output.tags == tomap(merge(run.minimal.tags, {
      "sodapopco:custom:feature"       = "stock-alerts"
      "sodapopco:custom:release-track" = "canary"
    }))
    error_message = "Custom tags must extend the unchanged baseline."
  }
}

