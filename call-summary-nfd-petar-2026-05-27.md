Hello Team,

Thank you for your time on the call. Please find below the call summary. Feel free to update any details if needed.

**// CALL SUMMARY //**

**Date and time:** 27 May 2026  
**Call attendees from Red Hat:** Yash  
**Call attendees from customer:** Petar Ivanov and team  

---

**Environment**

- **Platform:** VMware vSphere  
- **Method:** UPI with F5 load balancer  
- **OpenShift version:** 4.19 (RHOCP)  
- **Component:** Node Feature Discovery (NFD) Operator  
- **Namespace:** `openshift-nfd`  
- **NodeFeatureDiscovery instance:** `nfd-instance`  

---

**Issue**

After upgrade to OCP 4.19, the Node Feature Discovery (NFD) operator was unhealthy:

- `nfd-master` pod was unstable (startup probe failures on port 8080 / connection refused)  
- At times there were two `nfd-master` pods due to a stuck Deployment rollout  
- `nfd-master` ServiceAccount was missing during part of the investigation  
- OLM Subscription appeared missing when using `oc get subscription` (this was querying the ACM API, not OLM)  
- OLM Subscription was stuck in **UpgradePending** with an orphaned InstallPlan reference after applying KCS 7134611 (CSV was deleted during troubleshooting)  
- `NodeFeatureDiscovery` CR still had `spec.operand.image` pinned to an older digest (`sha256:fc8f3670...`), consistent with **OCPBUGS-66387** / **KCS 7134611**  

---

**Steps taken**

1. Confirmed OperatorGroup exists in namespace `openshift-nfd` (`openshift-nfd-lhpwh`).  
2. Used the correct OLM API for subscriptions: `oc get subscriptions.operators.coreos.com` (not `oc get subscription`, which queries ACM on this cluster).  
3. Recreated/reconciled the OLM Subscription `nfd` (channel: `stable`, source: `redhat-operators`).  
4. Removed `spec.startingCSV` pin (old 4.16 CSV) to allow clean upgrade to `nfd.4.19.0-202604200740`.  
5. Deleted the stuck/orphaned InstallPlan (`install-b9gfc`) so OLM could create a new InstallPlan and install the NFD CSV to **Succeeded**.  
6. Applied **KCS 7134611** / **OCPBUGS-66387** workaround on the `NodeFeatureDiscovery` CR:  
   - Backed up `nfd-instance`  
   - Deleted and re-applied the CR **without** `spec.operand.image`  
   - Did **not** delete the NFD CSV on the final fix  
7. Verified: NFD CSV **Succeeded**, single healthy `nfd-master` pod (1/1 Running), CR **Available**, no probe errors on port 8080.  

---

**Conclusion**

- **OLM issue:** Subscription/InstallPlan drift after CSV deletion during earlier troubleshooting left the subscription in **UpgradePending** with a missing InstallPlan reference. Resolved by recreating/reconciling the OLM subscription and allowing a new InstallPlan to complete.  
- **Operand issue:** Pinned `spec.operand.image` in `NodeFeatureDiscovery` (pre-4.19 pattern) caused the wrong operand image and `nfd-master` health probe failures on 4.19. Resolved per **KCS 7134611** by removing `spec.operand.image` and letting the operator manage the image.  
- **Status:** **Issue resolved.** NFD is operational.  

**Recommendations**

- On OCP 4.19, do not pin `spec.operand.image` in `NodeFeatureDiscovery` unless required by documentation.  
- When fixing NFD operand issues, update the `NodeFeatureDiscovery` CR; do not delete the NFD CSV.  
- On clusters with ACM installed, use `oc get subscriptions.operators.coreos.com` to check OLM operator subscriptions.  

**References**

- KCS: https://access.redhat.com/solutions/7134611  
- Bug: https://redhat.atlassian.net/browse/OCPBUGS-66387  

Please let us know if any corrections are needed or if further assistance is required.

Best regards,  
Yash  
