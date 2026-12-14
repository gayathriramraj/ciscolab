# XFCE inventory and directory lab
Follow Kubernetes_Complete_XFCE.docx in step order. Extract xfce-lab.zip in your home directory. Use only the dedicated invlab profile.
- source/ contains the previous Docker project for rebuilding if necessary.
- inventory.yaml and default.conf deploy the inventory application.
- directory/ contains the extra lab. Build v1 and v2 locally from inventory-django:k8s-lab. v2 deliberately returns HTTP 500 on search. Roll back to v1.
- client.py and load.py are piped into training Pods with kubectl exec. The CPU exercise is optional and runs for 90 seconds.
No real employee data or credentials are needed. Only use loopback web access. Deleting the cluster destroys the lab database.
