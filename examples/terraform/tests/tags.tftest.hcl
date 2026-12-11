variables {
  organization = "sodapopco"
}

run "minimal" {
  command = plan

  assert {
    condition     = length(output.tags) == 10 && output.tags["sodapopco:workload:owner"] == "inventory-engineering"
    error_message = "Expected ten tags and the accountable workload owner."
  }
}

run "complete" {
  command = plan

  variables {
    manifest_path = "../../tests/fixtures/valid/complete.yaml"
  }

  assert {
    condition = (
      length(output.tags) == 12 &&
      output.tags["sodapopco:business:market"] == "us" &&
      output.tags["sodapopco:source:path"] == "services/inventory-monitor" &&
      alltrue([for key, value in run.minimal.tags : lookup(output.tags, key, null) == value])
    )
    error_message = "Expected the same ten baseline tags plus market and source path."
  }
}
